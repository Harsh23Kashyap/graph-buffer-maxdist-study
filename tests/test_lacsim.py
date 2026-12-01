import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
import lacsim


def scan_dist(cached, pid, maxd):
    left = right = 32767
    s = set(cached)
    for i in range(pid + 1, pid + maxd + 1):
        if i in s:
            right = i - pid
            break
    for i in range(pid - 1, max(0, pid - maxd) - 1, -1):
        if i in s:
            left = pid - i
            break
    return min(left, right, maxd)


def test_bisect_distance_matches_linear_scan():
    rng = random.Random(0)
    for maxd in (1, 4, 50):
        c = lacsim.LAC(8, 1000)
        c.maxd = maxd
        for _ in range(300):
            c.cached = sorted(rng.sample(range(200), rng.randint(1, 40)))
            pid = rng.choice(c.cached)
            assert c.dist(pid) == scan_dist(c.cached, pid, maxd)


def test_gclock_counts_only_warm_misses_and_evicts_lowest():
    g = lacsim.GClock(2)
    for p in (5, 6):
        g.get(p)
    assert g.misses == 0
    g.get(5)
    g.get(7)
    assert g.misses == 1 and 6 not in g.slot and 5 in g.slot


def test_lac_counts_only_warm_misses():
    c = lacsim.LAC(3, 100)
    for p in (10, 11, 50):
        c.get(p)
    assert c.misses == 0
    c.get(70)
    assert c.misses == 1 and len(c.cached) == 3


def test_lac_prefers_evicting_isolated_page():
    c = lacsim.LAC(3, 1000, maxdist_rule="code")
    for p in (10, 11, 500):
        c.get(p)
    c.get(900)
    assert 500 not in c.slot and 10 in c.slot and 11 in c.slot


def test_maxdist_rules():
    assert lacsim.LAC(100, 4000).maxd == 4
    assert lacsim.LAC(100, 4000, maxdist_rule="text").maxd == 3900
