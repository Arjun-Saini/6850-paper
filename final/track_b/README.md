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

## Robustness R1–R6 and figures 2–3 (run Dec 4)

One command runs everything and logs each step's status and time to `results/run_log.json`. A failed step is logged and the run carries on.

```
python3 final/track_b/code/run_remaining.py              # all steps, ~25-35 min on 10 cores
python3 final/track_b/code/run_remaining.py r1 r2 r5     # just some steps
python3 final/track_b/code/run_remaining.py --quick      # smoke run (~1 min) into results/quick/ (git-ignored)
```

| Step | Relaxation (plan.md §5.5) | Script | Output | Est. time (10 cores) |
|---|---|---|---|---|
| r1 | Capacities: i.i.d. Gamma, mean 1, CV 0–1; covered iff usable capacity ≥ k − ½ (CV = 0 is the paper's model) | `code/robustness.py r1` | `results/r1_capacity.json` | ~3 min |
| r2 | Partial damage: a hit region knocks out each supplier with probability δ (δ = 1 is the paper's model) | `code/robustness.py r2` | `results/r2_partial_damage.json` | ~4 min |
| r5 | Cycles: all firms buy from one shared population (so chains can loop), Pareto(α) supplier popularity, α ∈ {uniform, 2.5, 1.5, 1.25}; N = 20,000, G = 2,000, 40 networks per point | `code/r5_cycles.py` | `results/r5_cycles.json` | ~10 min |
| r3 | Unequal clusters: φ\* for every partition of n ∈ {4, 6, 8} | `code/robustness.py r3` | `results/r3_unequal_clusters.json` | ~4 min |
| r4 | Mixed geographies: share of co-located / pairs / spread firms on a 0.05 simplex grid (n = 4, k = 2) | `code/robustness.py r4` | `results/r4_mixed_geographies.json` | ~2 min |
| r6 | Correlated shocks: clusters on a ring of adjacent regions, spillover ρ at the same marginal φ (ρ = 0 is the paper's model) | `code/robustness.py r6` | `results/r6_correlated_shocks.json` | ~6 min |
| fig2 | Figure 2: φ\* vs c, n = 12, k = 1–4, m = 1, 2 | `code/fig_phi_vs_c.py` | `figures/fig_phi_vs_c.pdf` | ~1 min |
| fig3 | Figure 3: robustness panel from the r*.json files | `code/fig_robustness.py` | `figures/fig_robustness_m{1,2}.pdf` | seconds |
| slow | Full tests including the B2 rescan (`RUN_SLOW=1`) | `tests/` | (pass/fail) | ~5 min |

The times above are the original estimates; the actual times are in `results/run_log.json` (about 11 minutes in total, 5 of them the full tests).

All of R1–R4 and R6 use one engine, `code/robust_core.py`. Each relaxation at its baseline level reduces exactly to `model.F` (`tests/test_robustness.py`). R1, R2 and R6 each save two things:
- `curves`: base-case φ\*_c against the level (n = 4, k = 2, x = 0.9, m = 1 and 2).
- `grid_summary`: the full B2 grid at a few levels, with the number of baseline reversals kept and new ones. The baseline rows reproduce B2's 110 active settings and 72 reversals.

R5 reuses the exploratory simulator's supplier sampling and E3/E5's nested-hit bisection, so its φ\*_sim is comparable to the paper's finite-network numbers.

## Diversification experiments (Dec 4): the main result

Does spreading suppliers across regions help? Two outcomes: the share of firms still working after a shock, and the shock that collapses the network. Main setting: n = 12 suppliers, k = 4 needed, m = 1 input, x = 0.9.

```
python3 final/track_b/code/diversification.py        # ~2 min, writes results/diversification.json
python3 final/track_b/code/fig_diversification.py    # fig_tradeoff, fig_when, fig_amount
```

1. **A second region only helps if it can keep a firm running by itself** (`fig_amount.pdf`). Moving 1 to 3 of the 12 suppliers (fewer than the 4 needed) gives no benefit in a moderate shock (68.6% → 68.4% of firms working) and lowers the collapse point (0.427 → 0.362). Moving 4 or more raises the working share, to 79.5% at an even split.
2. **Partial spreading can trade everyday protection for an earlier collapse** (`fig_tradeoff.pdf`, `fig_when.pdf`). With two regions, more firms work in every shock up to about 0.34, but the network collapses at 0.348 instead of 0.427. Across 29 settings (116 comparisons of a partial split with one region): 73 better or same on both outcomes, 32 trade-offs, 11 worse on both. Trade-offs start at k = 2 with one input and at k = 4 or 5 with more inputs; two regions are worse on both once firms need half their suppliers or more.
3. **Spreading fully never did worse than one region** on either outcome, in all 104 settings (n = 12 with x = 0.7, 0.9, 1.0; n = 8 with x = 0.9). This assumes regions fail independently: under correlated shocks (R6) full spreading can be the worst choice.

**Simulation.** Networks of 50,000 firms (10 per point) match the solved curves to within 0.004.

**Partial damage.** The trade-off fades as a hit region keeps more suppliers: comparisons that are a trade-off or worse go 43 → 28 → 17 → 3 of 116 as the share lost goes 100% → 90% → 80% → 60%. In the main setting it is gone at 80%.

"Moderate shock" is half of the earliest collapse point being compared; a quarter or three quarters gives nearly the same counts.

## Robustness results (Dec 4)

All steps and all 51 tests pass. "Base case" is n = 4, k = 2, m = 1, x = 0.9, where φ\* = 0.1946 (together), 0.1705 (pairs), 0.1946 (spread). With m = 2 the base case has no reversal even in the paper's model.

| Check | Does the reversal survive? | Evidence |
|---|---|---|
| R1 capacities | Yes | Pairs stay worst in the base case until every φ\* reaches 0 at CV = 1. Grid reversals: 72 → 71 / 56 / 43 / 20 at CV 0.1 / 0.25 / 0.5 / 1, while active settings fall 110 → 110 / 94 / 75 / 39 |
| R2 partial damage | Fades | Base case: pairs stop being worst between δ = 0.85 and 0.8. Grid reversals: 72 → 66 / 57 / 40 / 18 at δ = 0.95 / 0.9 / 0.8 / 0.6 |
| R3 unequal clusters | Stronger | 3+1 has φ\* = 0.1617, below 2+2. Moving one supplier to a second region lowers φ\* below co-location in 110 of 110 active settings; proof in `notes/one_supplier_moved.md` |
| R4 mixed geographies | Yes | The worst mix is all firms using pairs (m = 1); 229 of 231 mixes are below both extremes |
| R5 cycles | Yes | Pairs 0.171–0.174 vs 0.195–0.198 for the others, for every popularity tail; close to the tree values |
| R6 correlated shocks | Changes | Base case: above a spillover of about 0.2, full spreading becomes worst and co-location best. On the grid, the settings where an intermediate split is worst fall 72 → 43 at ρ = 1, but reversals of any kind rise 72 → 98 |

R5 originally hung: redrawing suppliers until they are distinct almost never ends when one firm holds nearly all of a region's popularity. `r5_cycles.py` now draws the set directly from the same distribution (tested).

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
