#!/usr/bin/env python3
"""
Optional: regenerate classes10.json, the list of all linear F7-free 3-graphs
with at most N vertices (no isolated vertices), up to isomorphism.

Needs networkx (pip install networkx).  Usage:  python3 gen_classes.py 10
(N = 10 takes a while; N = 8 or 9 is quick). Prints the number of classes
found; for N = 10 it should be 1140, matching classes10.json.
"""
import itertools
import json
import sys

import networkx as nx

from check_8_15 import has_F7


def incidence_graph(E):
    G = nx.Graph()
    for i, e in enumerate(E):
        G.add_node(("e", i), t=1)
        for v in e:
            G.add_node(("v", v), t=0)
            G.add_edge(("v", v), ("e", i))
    return G


def same_type(a, b):
    return a["t"] == b["t"]


def main():
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    level = [()]
    found = []
    while level:
        buckets = {}
        new = []
        for E in level:
            k = len(set(v for e in E for v in e))
            for t in itertools.combinations(range(N), 3):
                fresh = [v for v in t if v >= k]
                if fresh and fresh != list(range(k, k + len(fresh))):
                    continue
                if any(len(set(t) & set(f)) > 1 for f in E):
                    continue
                F = tuple(sorted(E + (t,)))
                if has_F7(F):
                    continue
                G = incidence_graph(F)
                key = (len(set(v for e in F for v in e)),
                       tuple(sorted(d for _, d in G.degree())),
                       nx.weisfeiler_lehman_graph_hash(G, node_attr="t", iterations=3))
                bucket = buckets.setdefault(key, [])
                if any(nx.is_isomorphic(G, H, node_match=same_type) for H in bucket):
                    continue
                bucket.append(G)
                new.append(F)
        found.extend(new)
        level = new
        if new:
            print("%d edges: %d classes" % (len(new[0]), len(new)), flush=True)
    print("total classes with at most %d vertices: %d" % (N, len(found)))
    if "--write" in sys.argv:
        json.dump([[list(e) for e in E] for E in found], open("classes%d.json" % N, "w"))
        print("written to classes%d.json" % N)


if __name__ == "__main__":
    main()
