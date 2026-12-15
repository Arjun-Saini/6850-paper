"""Theorem B, base case (task A4): n = 4, k = 2, m = 1, x = 0.9.

Computes from exploratory/code/model.py:
  * phi* for spread (c = 4), pairs (c = 2) and co-located (c = 1), at the exact tangency;
  * r_P, the largest fixed point of the pairs recursion at phi = phi*_pairs (the tangency point);

The tipping point is a tangency: (phi*, r*) solves F_c(r; phi) = r and dF_c/dr = 1. model.phi_star
bisects on phi with tol = 1e-6 and stops just below the tangency; near a tangency r* moves like the
square root of the distance, so that start is off by about 1e-3 in r (it gave 0.6787 / 0.6975 / 0.6910,
which were artifacts). This script refines the bisection start by solving the 2x2 system directly,
as Track B's b2_base_case.py does for m = 1, here for any m.
  * F_c(r_P) at phi*_pairs for each geography: Theorem B's hypothesis is F_X(r_P) > F_pairs(r_P) = r_P;
  * whether (s, p) = (1 - phi*_pairs, x r_P) lies in the Lemma A window from lemma_a_n4k2.py.

Usage:  python3 theorem_b_base_case.py      (writes ../results/theorem_b_base_case.json)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "exploratory", "code"))

import sympy as sp  # noqa: E402

from lemma_a_n4k2 import derive, s as s_sym  # noqa: E402
from model import F, largest_fixed_point, phi_star  # noqa: E402
from scipy.optimize import fsolve  # noqa: E402
from scipy.stats import binom  # noqa: E402

OUT = os.path.join(HERE, "..", "results", "theorem_b_base_case.json")
X, M, N, K = 0.9, 1, 4, 2
GEO = {"spread": 4, "pairs": 2, "co-located": 1}


def dF_dr(r, x, m, c, phi):
    """Exact dF_c/dr: F = G^m with G = sum_C Binom(C; c, 1-phi) S_k(C b, x r) and
    d/dp S_k(N, p) = N * Binom(k - 1; N - 1, p)."""
    b = N // c
    G = float(F(r, x, 1, N, K, c, phi))
    dG = x * sum(binom.pmf(C, c, 1.0 - phi) * C * b * binom.pmf(K - 1, C * b - 1, x * r)
                 for C in range(1, c + 1) if C * b >= K)
    return m * G ** (m - 1) * dG


def exact_tip(x, m, c):
    """(phi*, r*) at the tangency F = r, dF/dr = 1, started from model.phi_star's bisection."""
    phi0 = phi_star(x, m, N, K, c)
    if phi0 == 0:
        return 0.0, 0.0
    r0 = largest_fixed_point(x, m, N, K, c, phi0)
    sol, _, ok, msg = fsolve(lambda v: [float(F(v[1], x, m, N, K, c, v[0])) - v[1],
                                        dF_dr(v[1], x, m, c, v[0]) - 1.0],
                             [phi0, r0], full_output=True, xtol=1e-13)
    if ok != 1:
        raise RuntimeError(f"tangency solve failed (x={x}, m={m}, c={c}): {msg}")
    return float(sol[0]), float(sol[1])


def tangency(x, m):
    """phi* per geography (exact tangency), the pairs tangency point r_P, and F_c(r_P) at phi*_pairs."""
    tips = {g: exact_tip(x, m, c) for g, c in GEO.items()}
    phis = {g: t[0] for g, t in tips.items()}
    r_p = tips["pairs"][1]
    F_at = {g: float(F(r_p, x, m, N, K, c, phis["pairs"])) for g, c in GEO.items()}
    return phis, r_p, F_at


def other_cases():
    """Same check for other (m, x) with n = 4, k = 2: the hypothesis is sufficient, not necessary."""
    rows = []
    for m in (1, 2, 3):
        for x in (0.95, 1.0):
            phis, r_p, F_at = tangency(x, m)
            for g in ("spread", "co-located"):
                rows.append({"m": m, "x": x, "vs": g, "phi_pairs": phis["pairs"], "r_P": r_p,
                             "F_X_at_r_P": F_at[g], "phi_X": phis[g],
                             "hypothesis": bool(F_at[g] > r_p), "conclusion": bool(phis[g] > phis["pairs"])})
    return rows


def main():
    phis, r_p, F_at = tangency(X, M)
    phi_p = phis["pairs"]
    s_p, p_p = 1.0 - phi_p, X * r_p
    lo = float(derive()["p_minus"].subs(s_sym, sp.Float(s_p)))
    out = {
        "setting": {"x": X, "m": M, "n": N, "k": K},
        "phi_star": phis,
        "pairs_tangency": {"phi": phi_p, "s": s_p, "r_P": r_p, "p": p_p},
        "F_at_r_P": F_at,
        "hypothesis_holds": {g: bool(F_at[g] > F_at["pairs"]) for g in ("spread", "co-located")},
        "conclusion_holds": {g: bool(phis[g] > phi_p) for g in ("spread", "co-located")},
        "lemma_a_window_at_s": {"p_lo": lo, "p_hi": 2 / 3, "p_in_window": bool(lo < p_p < 2 / 3)},
        "other_cases_n4k2": other_cases(),
        "bisection_start_tol_1e-6": {"phi_pairs": phi_star(X, M, N, K, 2),
                                     "r_P": float(largest_fixed_point(X, M, N, K, 2, phi_star(X, M, N, K, 2))),
                                     "note": "superseded start values; the paper uses the exact tangency above"},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
