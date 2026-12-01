"""Python reimplementation of the LAC and GCLOCK page-cache simulation (Korkmaz, Ozsu, Daudjee, PVLDB 2025).

Written from the paper (Section 3, Algorithms 1 to 4) and checked line by line against the behaviour of the
authors' C++ simulator. Float32 page counters are emulated by rounding through array('f'), because the C++
code compares float sums against 4 and 0.
"""
import bisect
import math
import struct
from array import array

V_PAGE = 512
E_PAGE = 1024
_pack = struct.Struct("f")


def f32(x):
    return _pack.unpack(_pack.pack(x))[0]


class Layout:
    def __init__(self, edge_path, node_path):
        nodes, index, edges, degree = [], [], [], {}
        prev, cnt, deg, max_id = -1, 0, 0, 0
        with open(edge_path) as fh:
            for line in fh:
                a, b = line.split()
                s, d = int(a), int(b)
                if s > max_id:
                    max_id = s
                if d > max_id:
                    max_id = d
                if s != prev:
                    if cnt:
                        index.append(cnt)
                        nodes.append(prev)
                    # The C++ code records the previous source's degree here, so the last source has none.
                    degree.setdefault(prev, deg)
                    deg = 0
                    prev = s
                edges.append(d)
                cnt += 1
                deg += 1
        index.append(cnt)
        nodes.append(prev)
        self.edges, self.index, self.degree = edges, index, degree
        self.node_order = [-1] * (max_id + 1)
        for i, v in enumerate(nodes):
            self.node_order[v] = i
        with open(node_path) as fh:
            node_data = [int(x) for x in fh.read().split()]
        self.num_edge_blocks = -(-len(edges) // E_PAGE)
        self.num_node_blocks = -(-len(node_data) // V_PAGE)
        self.edge_block = [i // E_PAGE for i in range(len(edges))]
        self.node_block = [0] * len(node_data)
        for i, v in enumerate(node_data):
            self.node_block[v] = self.num_edge_blocks + i // V_PAGE
        self.total_pages = self.num_edge_blocks + self.num_node_blocks

    def capacity(self, pct):
        return (self.total_pages * pct) // 100 + (0 if (self.total_pages * pct) % 100 == 0 else 1)

    def fr_all_pages(self, src):
        """Page ids requested by one FR-ALL query (p = 0), in the C++ order."""
        out = [self.node_block[src]]
        if src >= len(self.node_order) or self.node_order[src] == -1:
            return out
        o = self.node_order[src]
        st = 0 if o == 0 else self.index[o - 1]
        en = self.index[o]
        out.append(self.edge_block[st])
        for i in range(st + 1, en):
            nb = self.edges[i]
            if self.degree.get(nb, 0) > 0:
                out.append(self.edge_block[i])
                out.append(self.node_block[nb])
        return out


class GClock:
    def __init__(self, capacity, k=4):
        self.cap, self.k = capacity, k
        self.ids = [-(i + 1) for i in range(capacity)]
        self.freq = [1] * capacity
        self.slot = {}
        self.hand = 0
        self.misses = 0

    def get(self, pid):
        s = self.slot.get(pid)
        if s is not None:
            if self.freq[s] < self.k:
                self.freq[s] += 1
            return True
        h = self.hand
        while True:
            self.freq[h] -= 1
            if self.freq[h] == 0:
                break
            h = (h + 1) % self.cap
        old = self.ids[h]
        self.slot.pop(old, None)
        if old > 0:
            self.misses += 1
        self.ids[h], self.freq[h] = pid, 1
        self.slot[pid] = h
        self.hand = (h + 1) % self.cap
        return False


class LAC:
    """maxdist_rule: 'code' = round(log10(N - c - 1)) as in the released simulator; 'text' = N - c (Section 3.4)."""

    def __init__(self, capacity, total_pages, k=4, maxdist_rule="code"):
        self.cap, self.k = capacity, k
        if maxdist_rule == "code":
            self.maxd = int(math.floor(math.log10(total_pages - capacity - 1) + 0.5))
        elif maxdist_rule == "text":
            self.maxd = total_pages - capacity
        else:
            raise ValueError(maxdist_rule)
        self.ids = [-(i + 1) for i in range(capacity)]
        self.freq = array("f", [1.0] * capacity)
        self.slot = {}
        self.cached = []
        self.hand = 0
        self.filled = 0
        self.misses = 0
        self.set_sum = 0.0
        self.set_n = 0

    def dist(self, pid):
        c = self.cached
        j = bisect.bisect_left(c, pid)
        best = self.maxd
        if j > 0 and pid - c[j - 1] < best:
            best = pid - c[j - 1]
        k = j + 1 if j < len(c) and c[j] == pid else j
        if k < len(c) and c[k] - pid < best:
            best = c[k] - pid
        return best

    def norm(self, pid):
        return f32(min(self.dist(pid), self.maxd) / self.maxd)

    def get(self, pid):
        s = self.slot.get(pid)
        if s is not None:
            inc = f32(1.0 - self.norm(pid))
            new = f32(self.freq[s] + inc)
            if new <= self.k:
                self.freq[s] = new
            return True
        if self.filled < self.cap:
            self.filled += 1
            h = self.hand
            self.ids[h] = None
        else:
            h = self._evict()
            self.misses += 1
        self.ids[h] = pid
        self.freq[h] = 1.0
        self.slot[pid] = h
        bisect.insort(self.cached, pid)
        self.hand = (h + 1) % self.cap
        return False

    def _evict(self):
        h = self.hand
        d = self.norm(self.ids[h])
        self.set_sum += d
        self.set_n += 1
        self.freq[h] = f32(self.freq[h] - d)
        turn = 0
        full = False
        while self.freq[h] > 0:
            h = (h + 1) % self.cap
            turn += 1
            if full or turn % self.cap == 0:
                full = True
                d = 1.0
            else:
                d = self.norm(self.ids[h])
                self.set_sum += d
                self.set_n += 1
            self.freq[h] = f32(self.freq[h] - d)
        old = self.ids[h]
        del self.slot[old]
        self.cached.pop(bisect.bisect_left(self.cached, old))
        return h


def run(layout, starts, policy, pct, block=None, maxdist_rule="code"):
    """Run FR-ALL over `starts`. Returns total warm-cache misses and, if block is set, misses per block of queries."""
    cap = layout.capacity(pct)
    cache = GClock(cap) if policy == "gclock" else LAC(cap, layout.total_pages, maxdist_rule=maxdist_rule)
    per_block, last = [], 0
    for qi, src in enumerate(starts):
        for pid in layout.fr_all_pages(src):
            cache.get(pid)
        if block and (qi + 1) % block == 0:
            per_block.append(cache.misses - last)
            last = cache.misses
    out = {"policy": policy, "pct": pct, "capacity": cap, "misses": cache.misses, "per_block": per_block}
    if policy == "lac":
        out["maxdist"] = cache.maxd
        out["mean_set"] = cache.set_sum / cache.set_n if cache.set_n else None
    return out


def read_starts(trace_path, first, count):
    out = []
    with open(trace_path) as fh:
        for i, line in enumerate(fh):
            if i < first:
                continue
            if i >= first + count:
                break
            out.append(int(line.split()[0]))
    return out
