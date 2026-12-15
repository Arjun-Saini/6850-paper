# Track A: theory

Lemma A, Claim 3 for any refinement, Theorem B and the large-n limit. Every Track A number comes from a script here and is saved in `results/`. The coverage and fixed-point code is imported from `exploratory/code/model.py`, which Track A never edits.

Setup and rerun (from the repo root):

```
pip install -r final/track_a/requirements.txt
python3 final/track_a/code/run_all.py        # regenerates results/ (about 7 minutes)
python3 -m pytest final/track_a/tests
```

| Task | Script | Result | Write-up |
|---|---|---|---|
| A3 Lemma A, n = 4, k = 2 | `code/lemma_a_n4k2.py` | `results/lemma_a_n4k2.json` | `notes/lemma_a_n4k2.md` |
| A6 Claim 3 for any refinement | `code/claim3_refinement.py` (uses `code/partition_coverage.py`) | `results/claim3_refinement.json` | `notes/claim3_refinement.md` |
| A4 Theorem B | `code/theorem_b_base_case.py` | `results/theorem_b_base_case.json` | `notes/theorem_b.md` |
| A5 Lemma A, general (n, k, c) | `code/lemma_a_general.py` | `results/lemma_a_general.json` | `notes/lemma_a_general.md` |
| A7 Large-n limit | `code/large_n.py` | `results/large_n.json` | `notes/large_n.md` |

## Status (Dec 15, 2026; what changed and why: `CHANGES.md`)

- **A3 (done):** the window is p₋(s) < p < 2/3 with p₋(s) = 2/(4s + √(2s(5s−3))), and it opens at s > (3−√3)/2. Track B's B1 grid search matches both edges to about 1e-15.
- **A6 (done):** Claim 3 holds for any refinement, unequal splits included. It does not hold for non-nested geographies with more clusters.
- **A4 (done):** proof, base case and grid evidence. The base case is now solved at the exact tangency: φ\*_pairs = 0.1705, r_P = 0.6778, F_spread(r_P) = 0.6964, F_co-located(r_P) = 0.6902 (same as Track B's `b2_base_case.json`). On Track B's B2 grid (110 active settings, 72 reversals) the condition is never contradicted and explains 59; it is sufficient, not necessary.
- **A5 (done):**
    - c = 2: proved for all (n, k), with an s-free cutoff p̂(n, k).
    - Other c: edge limits plus a numerical characterization.
    - Track B's B1 reproduces the grid counts and window edges.
- **A7 (done):** formal limit. Every intermediate c is strictly worse than spread, and for m = 1 than co-location too. The swap of limits is not proved.
- **A2 (citations, done Nov 18):** all plan.md [VERIFY] references are verified, and two k-out-of-n references were added and verified (`refs_track_a.bib`, `notes/citations.md`).
- **W2 (paper sections, done Dec 15):** Sections 2, 4, 5, 6 and draft Sections 1, 8 and the abstract are in `final/paper/sections/` (see `final/paper/README.md`).
