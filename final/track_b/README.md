# Track B: computation

Single-firm coverage, the grid-search test of Theorem B, and the key figure. The model is imported from `exploratory/code/model.py`, which Track B does not edit. Every Track B number comes from a script here and is saved in `results/`.

`cov(c, s, p, k, n)` lives in `final/track_b/code/coverage.py`.

| Task | Script | Output | Runtime |
|---|---|---|---|
| B1 `cov()` + §4 grid counts and n = 4, k = 2 window | `code/coverage.py`, `code/b1_grid.py` | `results/b1_grid.json` | seconds |
| B2 Theorem B on the grid-search settings | `code/b2_settings.py` | `results/b2_settings.json` | ~5 min |
| B2 base case at the exact tangency (n = 4, k = 2, m = 1, x = 0.9) | `code/b2_base_case.py` | `results/b2_base_case.json` | seconds |
| B3 key figure (paper): window in (s, p) + network paths | `code/b3_key_figure.py` | `figures/fig_key_window.pdf`, `results/b3_paths.json` | < 10 s |

Run from the repo root:

```
python3 final/track_b/code/b1_grid.py
python3 final/track_b/code/b2_settings.py
python3 final/track_b/code/b2_base_case.py
python3 final/track_b/code/b3_key_figure.py
python3 -m pytest final/track_b/tests                 # fast checks (~10 s)
RUN_SLOW=1 python3 -m pytest final/track_b/tests      # adds the full B2 scan (asserts 110 / 72)
```

## Results (Nov 22)

**B1.** The §4 grid counts reproduce exactly: n = 4, k = 2: 754 / 3500; (6, 2) 283, (6, 3) 606, (8, 2) 83, (8, 4) 543, (12, 3) 222, (12, 6) 616 out of 1600; k = 1: 0 for every n. The numeric window edges match Track A's closed form to about 1e-15.

**B2.** Of the 288 settings with k ≥ 2, **110** have a geography that tolerates a shock, and **72** of those reverse. The paper says "72 of the 109"; the count of 110 matches the earlier recheck in `exploratory/presentation-prep/aryavardhan/02-our-work-explained.md`.

| | Settings | Pairs (c, c2) |
|---|---|---|
| Reversal | 72 | 121 |
| Theorem B hypothesis holds | 59 | 85 |
| Hypothesis holds, no reversal (Theorem B says 0) | **0** | **0** |
| Reversal, hypothesis fails | 13 | 36 |

The 36 unexplained pairs are **not** near the window edge: coverage margins reach −0.12. 32 of them have m = 1, and 32 have co-location as the better geography (28 have both). In these cases, the better geography loses the single-point comparison at the loser's tipping point but still has a positive fixed point at lower reliability. Example (n = 8, k = 2, m = 1, x = 0.9; co-located vs spread): at φ\*_spread = 0.5422, r_spread = 0.5259 and F_coloc(0.5259) = 0.4356, yet co-location's largest fixed point there is 0.3645 > 0. Theorem B compares the two maps only at one point, so it cannot see this.

**Base case at the exact pairs tangency** (`code/b2_base_case.py` → `results/b2_base_case.json`; n = 4, k = 2, m = 1, x = 0.9; F = r and F′ = 1 solved directly with the exact derivative): φ\*_P = 0.170541, r_P = 0.677802, p_P = 0.610022, F_spread(r_P) = 0.696428, F_coloc(r_P) = 0.690236. plan.md's 0.678 / 0.696 / 0.690 are right. Track A's 0.6787 / 0.6975 / 0.6910 come from φ\* bisected only to 1e-6 (`model.phi_star`'s default): the script reproduces them exactly at that tolerance (r = 0.678745, F_spread = 0.697472, F_coloc = 0.691019). Near a tangency, r converges like the square root of the tolerance. Theorem B's conclusion is the same either way: co-location beats pairs (margin +0.0124), and spread vs pairs is outside the hypothesis (margin −0.0249) and does not reverse.

## Definitions

- **Window** (single firm): some c with 1 < c < n, c | n, has C_c(s, p) < min(C_1, C_n). For n = 4, k = 2 this is Track A's p₋(s) < p < 2/3.
- **Active setting**: some geography has φ\* > 0.
- **Reversal** (network): some refinement c | c2 has φ\*_c > φ\*_c2 + 1e-4, as in `model.refinement_violations`.
- **Theorem B hypothesis** for a pair (c, c2): at c2's tipping point (s₂, p₂) = (1 − φ\*_c2, x·r\*_c2), C_c(s₂, p₂) > C_c2(s₂, p₂) + 1e-9. It must imply a reversal.
- Tipping points are bisected to 1e-9 so that r at the tipping point is within about 1e-5 of the tangency value.

## Notes

- Track A's "reversal without the hypothesis" example (n = 4, k = 2, m = 1, x = 1, pairs vs co-located) is a boundary case. The pairs tipping point is exactly (s, p) = (3/4, 2/3), with φ\*_pairs = 1/4: there C₂ = p with slope 1, and C₁ = C₂. So it sits on the window's edge, not outside it. `tests/test_track_b.py::test_pairs_x1_exact_tangency` checks this.
