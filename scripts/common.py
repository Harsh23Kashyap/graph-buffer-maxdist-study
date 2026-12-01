import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))

DATA = os.path.join(ROOT, "cache", "datasets", "lac-gorder")
EDGE = os.path.join(DATA, "amazon_goEdge.txt")
NODE = os.path.join(DATA, "amazon_goNode.txt")
TRACE = os.path.join(ROOT, "cache", "repos", "graphs-LAC", "LAC", "workloads", "WorkloadTraceAmazon500K")
INPUT_SHA256 = {
    EDGE: "a67a803a68cc8155be66f74246b4fba91974922984616eac2c73051e4eeb3c37",
    NODE: "2608df0718575b21cb280a3dd99e0ccd1b630c08371a254d3065d05521f2601a",
}
CACHE_PCTS = (5, 10, 20, 30)
