c5b_check_8_15 - computer checks for
"Sidon subsets of (4,5)-sets: the constant is at least 8/15"

WHAT IT CHECKS
1. The main inequality 15*tau <= 3n + 4m + 2c on all 1,140 linear F7-free
   3-uniform hypergraphs with at most 10 vertices (file classes10.json),
   and lists the connected cases with equality.
2. The named equality cases from Section 7 of the paper, and F7 itself
   (which breaks the inequality, so the F7-free condition is needed).
3. 3,300 random linear F7-free hypergraphs with 9 to 30 vertices.
4. 14 explicit (4,5)-sets with 6 to 21 numbers (including Ma-Tang's MT14)
   and 225 random (4,5)-sets. For each one it checks the (4,5) property,
   that its 3-AP hypergraph is linear, F7-free and has m <= n - 2c,
   computes the largest Sidon subset exactly (and checks it is Sidon),
   and confirms that it has at least 8N/15 elements.

All arithmetic is exact (integers). Transversal numbers are computed
exactly by branch and bound.

HOW TO RUN
Needs Python 3.8 or newer and nothing else.
    python3 check_8_15.py           (about 20 seconds)
    python3 check_8_15.py --quick   (skips the random tests)
The last line should read:  ALL CHECKS PASSED
Compare your output with expected_output.txt.

OPTIONAL: REBUILD THE LIST OF 1,140 HYPERGRAPHS
    pip install networkx
    python3 gen_classes.py 10       (about 30 seconds)
It searches all linear F7-free hypergraphs with at most 10 vertices, up
to isomorphism, and should print "total classes with at most 10
vertices: 1140". Add --write to save the list as classes10.json.

FILES
check_8_15.py        the checks
classes10.json       the 1,140 hypergraphs (lists of edges)
gen_classes.py       optional generator for classes10.json
expected_output.txt  output of a full run
