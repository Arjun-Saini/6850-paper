# Theorem B: single-firm reversal at the tipping point ⇒ network reversal (A4)

Numbers here come from `code/theorem_b_base_case.py` → `results/theorem_b_base_case.json`, and `tests/test_theorem_b.py` checks them. The grid evidence (110 active settings, 72 reversals) is Track B's B2, summarized at the end.

**Result.** Let r_P > 0 be the pairs network's reliability at its own tipping point φ\*_P. If another geography X gives a single firm strictly more coverage than pairs at (s, p) = (1 − φ\*_P, x·r_P), then φ\*_X > φ\*_P, for any number of inputs m. For n = 4, k = 2 this means the network reversal holds whenever the pairs tipping point lands in Lemma A's window. It does in the base case: p = 0.611 lies in (0.426, 2/3) at s = 0.829.

## Setting

For a geography c, the recursion is F_c(r; φ) = C_c(1 − φ, x·r)^m on [0, 1], where C_c(s, p) is the single-firm coverage. C_c is a polynomial in (s, p), so F_c is continuous in (r, φ), and 0 ≤ F_c ≤ 1. Coverage is non-decreasing in p and in s: couple the draws, and a surviving region or usable supplier stays one when s or p rises. Let r\*_c(φ) be the largest fixed point of F_c(·; φ), and φ\*_c = sup{φ : r\*_c(φ) > 0}.

## Steps

**Lemma 1 (comparison).** Let G be continuous on [0, 1] with G ≤ 1. If G(a) ≥ a for some a in [0, 1], then G has a fixed point in [a, 1], so its largest fixed point is ≥ a.

*Proof.* h(r) = G(r) − r is continuous with h(a) ≥ 0 and h(1) ≤ 0. The intermediate value theorem gives a root in [a, 1]. ∎

**Lemma 2 (the tangency point is a fixed point).** r\*_c(φ) is non-increasing in φ. Let L = lim_{φ↑φ\*_c} r\*_c(φ). Then L is a fixed point of F_c(·; φ\*_c), and r\*_c(φ\*_c) = L.

*Proof.* If φ₁ < φ₂, then F_c(·; φ₂) ≤ F_c(·; φ₁) pointwise, since coverage is monotone in s. Apply Lemma 1 to G = F_c(·; φ₁) at a = r\*_c(φ₂): this gives r\*_c(φ₁) ≥ r\*_c(φ₂). So the limit L exists. By joint continuity, F_c(L; φ\*_c) = L. Then r\*_c(φ\*_c) ≥ L, because L is a fixed point, and r\*_c(φ\*_c) ≤ L, by monotonicity. ∎

So when the collapse in φ is abrupt (L > 0), the tipping point is attained, and r_P := r\*_P(φ\*_P) > 0 is a fixed point there. For km ≥ 2 the exploratory paper's Claim 1 gives an abrupt collapse in x. Here L > 0 is a hypothesis, checked numerically: r_P = 0.6778 in the base case.

**Theorem B.** Let r_P = r\*_P(φ\*_P) > 0 and s_P = 1 − φ\*_P. If C_X(s_P, x·r_P) > C_P(s_P, x·r_P), then φ\*_X > φ\*_P.

*Proof.* Since y ↦ yᵐ is strictly increasing on [0, 1], F_X(r_P; φ\*_P) > F_P(r_P; φ\*_P) = r_P. By continuity in φ there is a δ > 0 with F_X(r_P; φ) > r_P for all φ in [φ\*_P, φ\*_P + δ]. By Lemma 1, r\*_X(φ) ≥ r_P > 0 on that interval, so φ\*_X ≥ φ\*_P + δ. ∎

**Corollary (n = 4, k = 2).** If p_P = x·r_P lies in the A3 window, p₋(s_P) < p_P < 2/3, then φ\*_pairs < min(φ\*_spread, φ\*_co-located), for any m.

## Base case (n = 4, k = 2, m = 1, x = 0.9), from code

The tipping point is a tangency, so `theorem_b_base_case.py` solves F_c(r; φ) = r and dF_c/dr = 1 directly (exact derivative, any m), starting from `model.phi_star`'s bisection. Values below are from `results/theorem_b_base_case.json` and match Track B's `results/b2_base_case.json`.

| | spread | pairs | co-located |
|---|---|---|---|
| φ\* | 0.1946 | 0.1705 | 0.1946 |
| F_c(r_P) at φ\*_pairs | 0.6964 | 0.6778 (= r_P) | 0.6902 |

At the pairs tangency, s_P = 0.8295, r_P = 0.6778 and p_P = 0.6100. The A3 window at s_P is (0.4258, 2/3), so p_P is inside it and the corollary applies. plan.md's 0.678 / 0.696 / 0.690 are right.

**Correction (Dec 15, 2026).** Earlier versions of this note, the results file and the test gave r_P = 0.6787, F_spread = 0.6975 and F_co-located = 0.6910. Those came from φ\*_pairs bisected only to 1e-6 (`model.phi_star`'s default). Near a tangency r\* moves like the square root of the distance to φ\*, so r was off by about 1e-3. Theorem B's conclusion is the same either way. See `../CHANGES.md`.

## The condition is sufficient, not necessary

The script also runs n = 4, k = 2 for m ∈ {1, 2, 3} and x ∈ {0.95, 1.0}. In every case where the hypothesis holds, the conclusion holds. There is one case where the conclusion holds without the hypothesis: m = 1, x = 1.0 against co-location. It is a boundary case, not a clear miss: the pairs tipping point is exactly (s, p) = (3/4, 2/3) with φ\*_pairs = 1/4, and there C_co-located = C_pairs, so F_co-located(r_P) = r_P = 2/3 and the strict hypothesis fails only by equality (Track B's `tests/test_track_b.py::test_pairs_x1_exact_tangency` checks this). φ\*_co-located = 0.2752 > φ\*_pairs = 0.2500. For m ≥ 2, co-location fails both the hypothesis and the conclusion, as Claim 2 (several inputs) predicts.

## Evidence across the grid (Track B's B2)

From Track B's `results/b2_settings.json` (not rerun here): of the 288 settings with k ≥ 2, **110** have a geography that tolerates a shock (earlier notes said 109; 110 is the count in the results file), and **72** of those reverse. Theorem B's hypothesis holds in 59 settings (85 pairs), and every one of them reverses (0 counterexamples). 13 reversing settings (36 pairs) are not explained; their single-firm margins run from about −0.00001 to −0.12 (median −0.019, 12 of 36 within 0.01), 32 of the 36 have m = 1, and in 32 the better geography is co-location. So the condition is sufficient, not necessary, and the misses are mostly not borderline. Paper text: `final/paper/sections/sec5_theorem_b.tex`.
