#!/usr/bin/env python3
"""
Computer checks for the theorem

    15 * tau(H) <= 3n + 4m + 2c   for every linear, F7-free 3-uniform hypergraph H

and for its consequence: every (4,5)-set of N numbers contains a Sidon set of
at least 8N/15 numbers.

Standard library only. Run:   python3 check_8_15.py
(well under a minute). Add --quick to skip the random tests.

n = number of vertices lying in an edge, m = number of edges,
c = number of connected components, tau = size of a smallest transversal
(a vertex set meeting every edge).
"""
import itertools
import json
import os
import random
import sys
import time

QUICK = "--quick" in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
FAILURES = []


def fail(msg):
    FAILURES.append(msg)
    print("   FAIL:", msg)


# ---------------------------------------------------------------- hypergraphs

def vertices(E):
    return sorted(set(v for e in E for v in e))


def components(E):
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in E:
        parent[find(a)] = find(b)
        parent[find(a)] = find(c)
    return len(set(find(v) for v in vertices(E)))


def is_linear(E):
    seen = set()
    for e in E:
        for pair in itertools.combinations(sorted(e), 2):
            if pair in seen:
                return False
            seen.add(pair)
    return True


def has_F7(E):
    """F7 = {012, 034, 056, 135, 246}: a centre x with three edges
    {x,p1,r1}, {x,p2,r2}, {x,p3,r3}, plus the edges {p1,p2,p3}, {r1,r2,r3}."""
    edges = set(frozenset(e) for e in E)
    at = {}
    for e in E:
        for v in e:
            at.setdefault(v, []).append(e)
    for x, lst in at.items():
        if len(lst) < 3:
            continue
        for e1, e2, e3 in itertools.combinations(lst, 3):
            p = [tuple(v for v in e if v != x) for e in (e1, e2, e3)]
            for s1 in (0, 1):
                for s2 in (0, 1):
                    one = frozenset((p[0][0], p[1][s1], p[2][s2]))
                    two = frozenset((p[0][1], p[1][1 - s1], p[2][1 - s2]))
                    if one in edges and two in edges:
                        return True
    return False


def tau(E):
    """Exact transversal number by branch and bound."""
    if not E:
        return 0
    E = [frozenset(e) for e in E]
    at = {}
    for i, e in enumerate(E):
        for v in e:
            at.setdefault(v, []).append(i)
    # greedy upper bound
    hit = [False] * len(E)
    greedy = 0
    while not all(hit):
        v = max(at, key=lambda u: sum(1 for i in at[u] if not hit[i]))
        for i in at[v]:
            hit[i] = True
        greedy += 1
    best = [greedy]
    cover = [0] * len(E)

    def lower_bound():
        used = set()
        k = 0
        for i, e in enumerate(E):
            if cover[i] == 0 and not (e & used):
                used |= e
                k += 1
        return k

    def search(size):
        try:
            i = cover.index(0)
        except ValueError:
            if size < best[0]:
                best[0] = size
            return
        if size + lower_bound() >= best[0]:
            return
        for v in E[i]:
            for j in at[v]:
                cover[j] += 1
            search(size + 1)
            for j in at[v]:
                cover[j] -= 1

    search(0)
    return best[0]


def T1_slack(E):
    n, m, c, t = len(vertices(E)), len(E), components(E), tau(E)
    return 3 * n + 4 * m + 2 * c - 15 * t, (n, m, c, t)


def parse(s):
    """'012 034' -> [(0,1,2),(0,3,4)]; letters A.. stand for 10.."""
    def val(ch):
        return int(ch) if ch.isdigit() else 10 + ord(ch) - ord("A")
    return [tuple(val(ch) for ch in w) for w in s.split()]


# ---------------------------------------------------------------- (4,5)-sets

def is_45_set(A):
    for Q in itertools.combinations(A, 4):
        if len(set(abs(a - b) for a, b in itertools.combinations(Q, 2))) < 5:
            return False
    return True


def three_APs(A):
    S = set(A)
    out = []
    for x, z in itertools.combinations(sorted(A), 2):
        if (x + z) % 2 == 0 and (x + z) // 2 in S:
            out.append((x, (x + z) // 2, z))
    return out


def is_sidon(S):
    sums = [a + b for a, b in itertools.combinations_with_replacement(sorted(S), 2)]
    return len(sums) == len(set(sums))


def largest_sidon(A):
    """h(A) = |A| - tau(H(A)); also returns one largest Sidon subset."""
    E = three_APs(A)
    t = tau(E)
    for T in itertools.combinations(vertices(E), t):
        if all(set(e) & set(T) for e in E):
            S = [a for a in A if a not in T]
            return len(A) - t, S, E, t
    return len(A), list(A), E, 0


# ---------------------------------------------------------------- the checks

def check_small_classes():
    print("1. All 1,140 linear F7-free 3-graphs with at most 10 vertices")
    classes = json.load(open(os.path.join(HERE, "classes10.json")))
    worst = None
    equality = []
    for E in classes:
        E = [tuple(e) for e in E]
        if not is_linear(E) or has_F7(E):
            fail("class is not linear and F7-free: %s" % E)
            continue
        s, data = T1_slack(E)
        if s < 0:
            fail("15 tau > 3n + 4m + 2c on %s %s" % (E, data))
        if worst is None or s < worst:
            worst = s
        if s == 0 and data[2] == 1:
            equality.append(data)
    print("   %d classes checked, smallest slack %d" % (len(classes), worst))
    print("   connected equality cases (n, m, c, tau):", sorted(equality))


def check_named():
    print("2. Named examples")
    J = parse("012 034 056 137 258 459 689")
    chain = []
    for k in range(3):
        chain += [tuple(v + 10 * k for v in e) for e in J]
    chain.append((7, 17, 27))
    tree = parse("012 345 678 9AB CDE 036 79C")
    named = [
        ("single edge", parse("012"), 0),
        ("(9,4,1,3): three disjoint edges and one meeting each", parse("012 345 678 036"), 0),
        ("J (10,7,1,4)", J, 0),
        ("(10,7,1,4) #2", parse("012 034 056 078 135 247 689"), 0),
        ("(10,7,1,4) #3", parse("012 034 056 135 178 279 468"), 0),
        ("(10,7,1,4) #4", parse("012 034 056 135 278 479 689"), 0),
        ("(10,7,1,4) #5", parse("012 034 056 137 258 469 789"), 0),
        ("three copies of J joined by an edge (30,22,1,12)", chain, 0),
        ("hypertree with a perfect matching (15,7,1,5)", tree, 0),
    ]
    for name, E, expected in named:
        ok_class = is_linear(E) and not has_F7(E)
        s, data = T1_slack(E)
        status = "equality" if s == 0 else "slack %d" % s
        print("   %-52s %s: %s" % (name, data, status))
        if not ok_class or s != expected:
            fail("%s: expected linear, F7-free, slack %d" % (name, expected))
    F7 = parse("012 034 056 135 246")
    s, data = T1_slack(F7)
    print("   %-52s %s: slack %d (F7 itself breaks it)" % ("F7", data, s))
    if s >= 0:
        fail("F7 should violate the inequality")


def random_linear_F7_free(n_vertices, tries, rng):
    E = []
    pairs = set()
    for _ in range(tries):
        t = tuple(sorted(rng.sample(range(n_vertices), 3)))
        p = list(itertools.combinations(t, 2))
        if any(q in pairs for q in p):
            continue
        if has_F7(E + [t]):
            continue
        E.append(t)
        pairs.update(p)
    return E


def check_random():
    print("3. Random linear F7-free 3-graphs")
    rng = random.Random(757)
    count = 0
    worst = None
    t0 = time.time()
    for n_vertices in range(9, 31):
        for _ in range(150):
            tries = rng.randint(n_vertices, 4 * n_vertices)
            E = random_linear_F7_free(n_vertices, tries, rng)
            if not E:
                continue
            s, data = T1_slack(E)
            count += 1
            if s < 0:
                fail("random counterexample %s %s" % (E, data))
            if worst is None or s < worst:
                worst = s
    print("   %d random hypergraphs with 9 to 30 vertices, smallest slack %d (%.0f s)"
          % (count, worst, time.time() - t0))


EXAMPLE_SETS = {
    "running example (n = 6)": [0, 4, 7, 8, 9, 14],
    "n = 7": [0, 8, 11, 14, 16, 18, 28],
    "n = 8": [0, 10, 12, 14, 17, 20, 28, 46],
    "n = 9": [0, 20, 24, 39, 40, 41, 48, 58, 76],
    "n = 10": [0, 43, 60, 68, 77, 79, 86, 93, 109, 158],
    "O (n = 11)": [0, 49, 75, 83, 98, 101, 117, 119, 121, 159, 269],
    "n = 12": [0, 92, 95, 107, 119, 184, 188, 190, 238, 261, 284, 384],
    "n = 13": [0, 80, 147, 160, 173, 242, 265, 282, 288, 294, 346, 404, 635],
    "MT14 (Ma-Tang)": [0, 136, 200, 243, 246, 249, 272, 286, 298, 323, 400, 528, 596, 1056],
    "SK14": [0, 498, 540, 705, 768, 886, 912, 938, 996, 1067, 1080, 1222, 1336, 1904],
    "n = 15": [0, 746, 848, 950, 1492, 1836, 1900, 2034, 2619, 2824, 2952, 3029, 3402, 4068, 5312],
    "n = 17": [0, 3233, 3591, 3949, 4336, 5033, 6117, 6287, 6371, 6455, 6466, 7877, 7898, 8672,
               9341, 9383, 12311],
    "n = 19": [0, 1804, 1848, 3586, 3597, 3608, 3696, 3806, 4015, 4444, 5368, 5931, 6435, 6939,
               7040, 7418, 7897, 8149, 9863],
    "SK21": [0, 23430, 25844, 28258, 29536, 30246, 33228, 38198, 46860, 56516, 60492, 82416,
             82786, 83156, 89631, 95551, 96106, 108316, 109796, 111276, 127001],
}


def check_one_set(name, A, verbose):
    if not is_45_set(A):
        fail("%s is not a (4,5)-set" % name)
        return
    h, S, E, t = largest_sidon(A)
    N = len(A)
    n = len(vertices(E))
    m = len(E)
    c = components(E) if E else 0
    ok = (is_linear(E) and not has_F7(E) and is_sidon(S)
          and 15 * t <= 3 * n + 4 * m + 2 * c and m <= n - 2 * c and 15 * h >= 8 * N)
    if verbose:
        print("   %-24s N=%2d  3-APs=%2d  h=%2d  8N/15=%5.2f  %s"
              % (name, N, m, h, 8 * N / 15, "ok" if ok else "FAIL"))
    if not ok:
        fail("%s: some check failed (h=%d, N=%d, m=%d, c=%d, tau=%d)" % (name, h, N, m, c, t))


def random_45_set(size, top, rng):
    A = []
    for _ in range(50 * size):
        a = rng.randint(0, top)
        if a in A:
            continue
        good = True
        for T in itertools.combinations(A, 3):
            Q = T + (a,)
            if len(set(abs(x - y) for x, y in itertools.combinations(Q, 2))) < 5:
                good = False
                break
        if good:
            A.append(a)
            if len(A) == size:
                break
    return sorted(A)


def check_sets():
    print("4. (4,5)-sets: H(A) linear and F7-free, m <= n - 2c, and h(A) >= 8N/15")
    for name, A in EXAMPLE_SETS.items():
        check_one_set(name, A, True)
    if QUICK:
        return
    rng = random.Random(15)
    count = 0
    for size in range(8, 17):
        for _ in range(25):
            A = random_45_set(size, 3 * size, rng)
            check_one_set("random", A, False)
            count += 1
    print("   plus %d random (4,5)-sets with 8 to 16 elements: all ok unless FAIL shown" % count)


def main():
    t0 = time.time()
    check_small_classes()
    check_named()
    if not QUICK:
        check_random()
    check_sets()
    print()
    if FAILURES:
        print("FAILED: %d problem(s) found." % len(FAILURES))
        sys.exit(1)
    print("ALL CHECKS PASSED (%.0f s)." % (time.time() - t0))


if __name__ == "__main__":
    main()
