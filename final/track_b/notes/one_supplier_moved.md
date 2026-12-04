# Moving one supplier to a second region always backfires when k ≥ 2

**Claim.** Let n ≥ 3 and k ≥ 2, and suppose the co-located network tolerates some shock (φ\*_together > 0). Moving one supplier to a second region, so clusters of n − 1 and 1, strictly lowers the tipping point: φ\*_(n−1)+1 < φ\*_together, for any number of inputs m. By Claim 2, φ\*_together ≤ φ\*_spread, so this split is worse than both extremes.

**Proof.** Write s = 1 − φ and p = x·r.

1. *One firm.* If the main region is hit, at most 1 supplier is left, which is fewer than k. So the input is covered only if the main region survives:

       C_(n−1)+1 = s·[s·S_k(n, p) + (1 − s)·S_k(n−1, p)] < s·S_k(n, p) = C_together    for 0 < s < 1, 0 < p < 1,

   because S_k(n−1, p) < S_k(n, p).
2. *Network.* If φ\*_(n−1)+1 = 0, the claim is immediate. Otherwise let r₀ be the largest fixed point of the split network at its own tipping point. Because km ≥ 2, F(r) = O(r²) near 0, so positive fixed points stay bounded away from 0 and r₀ > 0. Step 1 is the hypothesis of Theorem B (Track A, `theorem_b.md`) at that point, with co-location as the better geography. So φ\*_together > φ\*_(n−1)+1. ∎

(In step 2, p = x·r₀ < 1 because r₀ ≤ s < 1.)

**Check.** `code/robustness.py r3` → `results/r3_unequal_clusters.json`, `one_moved_below_together`: 110 of 110 settings with a positive tipping point (n ∈ {4, 6, 8}, k ≥ 2).

**Status.** Written Dec 4; not yet checked by Track A.
