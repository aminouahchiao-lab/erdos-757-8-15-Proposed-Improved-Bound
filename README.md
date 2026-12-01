# Sidon subsets of (4,5)-sets: the constant is at least 8/15

Amin Ouahchi, December 1, 2026

**Claim.** Every (4,5)-set of n real numbers contains a Sidon set of at least 8n/15 elements. This would raise the best lower bound recorded for [Erdős problem #757](https://www.erdosproblems.com/757) (constant C5b in [Tao's optimization constants table](https://teorth.github.io/optimizationproblems/constants/5b.html)) from 9001/17000 ≈ 0.52947 to 8/15 ≈ 0.5333.

**Status: preprint, posted for checking.** The proof was found by Claude Fable 5.2 and refereed line by line by Claude Opus 5.5 (both Anthropic), and it passes the computer checks below. The author is working through the proof. No human mathematician has yet verified every step. Corrections are very welcome: please open an issue.

## The result

The main theorem: every linear 3-uniform hypergraph H with no copy of F7 (the affine plane of order 3 with two points removed) satisfies

    15 τ(H) ≤ 3n + 4m + 2c,

where n, m and c are the numbers of non-isolated vertices, edges and components. The 3-term progressions of a (4,5)-set form such a hypergraph with m ≤ n − 2c, which gives h(A) ≥ (8|A| + 6c)/15.

| Bound on c* | Value | Source |
| --- | --- | --- |
| Lower | 9/17 ≈ 0.5294 | [Ma and Tang, arXiv:2602.23282](https://arxiv.org/abs/2602.23282) |
| Lower | 9001/17000 ≈ 0.52947 | [Gilson, open-problems-lab](https://github.com/kyleglsn22-spec/open-problems-lab) (Lean) |
| Lower | **8/15 ≈ 0.5333** | **this paper** |
| Upper | 5/9 ≈ 0.5556 | [Erdős Problem a Day](https://erdosproblemaday.com/day/757-reader-five-ninths-refereed); Lean proof by Gilson |

## Files

- `paper.pdf`: the paper (11 pages)
- `paper.tex`: its LaTeX source
- `c5b_check_8_15/`: the computer checks (Python, standard library only)

## Reproduce the checks

    cd c5b_check_8_15
    python3 check_8_15.py

It takes about 20 seconds and should end with `ALL CHECKS PASSED`. It checks the main inequality on all 1,140 linear F7-free hypergraphs with at most 10 vertices, on the equality cases of the paper and on 3,300 random hypergraphs. It also checks 239 (4,5)-sets: their hypergraphs, their exact largest Sidon subsets, and the bound 8n/15. Optionally, `pip install networkx` and `python3 gen_classes.py 10` regenerate the list of 1,140 hypergraphs from scratch.

## AI use

The proof was found by Claude Fable 5.2 (Anthropic) in prompted problem-solving sessions designed and run by the author. Claude Opus 5.5 (Anthropic) refereed it, wrote the computer checks and drafted the paper.
