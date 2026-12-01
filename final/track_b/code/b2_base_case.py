"""B2 base case: Theorem B at the exact tipping points for n = 4, k = 2, m = 1, x = 0.9.

At a geography's tipping point phi*_c the largest fixed point of r -> F_c(r; phi) is a tangency, so
(phi*_c, r*_c) solves F_c(r; phi) = r and dF_c/dr = 1. This script solves that 2x2 system directly
(no bisection on phi), then evaluates the other geographies' maps at the pairs tipping point r_P:
Theorem B's hypothesis for (co-located, pairs) is F_coloc(r_P) > r_P, and for (pairs, spread) is
F_pairs(r_S) > r_S.

It also shows where Track A's 0.6787 / 0.6975 / 0.6910 come from: model.phi_star with its default
tol = 1e-6 stops up to 1e-6 below the tangency, and near a tangency r* moves like the square root of
the distance, so r is off by about 1e-3.

Usage:  python3 b2_base_case.py      (writes ../results/b2_base_case.json; a few seconds)
"""
import json
import os

import coverage  # noqa: F401  (puts exploratory/code on sys.path)
from model import F, largest_fixed_point, phi_star, phi_star_closed_form
from scipy.optimize import fsolve
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "results", "b2_base_case.json")

BASE = dict(x=0.9, m=1, n=4, k=2)
GEOS = {1: "co-located", 2: "pairs", 4: "spread"}


def f(c, r, phi):
    return float(F(r, BASE["x"], BASE["m"], BASE["n"], BASE["k"], c, phi))


def dfdr(c, r, phi):
    """Exact dF_c/dr for m = 1, using d/dp P[Bin(N, p) >= k] = N * Binom(k - 1; N - 1, p)."""
    x, m, n, k = BASE["x"], BASE["m"], BASE["n"], BASE["k"]
    assert m == 1
    b = n // c
    return x * sum(binom.pmf(j, c, 1.0 - phi) * j * b * binom.pmf(k - 1, j * b - 1, x * r)
                   for j in range(1, c + 1) if j * b >= k)


def tangency(c, phi0, r0):
    """Solve F_c(r; phi) = r, F_c'(r; phi) = 1 from a nearby start (phi0, r0)."""
    sol, info, ok, msg = fsolve(lambda v: [f(c, v[1], v[0]) - v[1], dfdr(c, v[1], v[0]) - 1.0],
                                [phi0, r0], full_output=True, xtol=1e-13)
    if ok != 1:
        raise RuntimeError(f"tangency solve failed for c = {c}: {msg}")
    phi, r = map(float, sol)
    return dict(phi_star=phi, r_tip=r, p_tip=BASE["x"] * r, s_tip=1.0 - phi,
                residual_F=f(c, r, phi) - r, residual_dF=dfdr(c, r, phi) - 1.0)


def at(c_tip, tips):
    """Every geography's map evaluated at c_tip's tipping point (phi, r)."""
    phi, r = tips[c_tip]["phi_star"], tips[c_tip]["r_tip"]
    return {str(c): f(c, r, phi) for c in GEOS}


def bisected(tol):
    """What model.phi_star at this tolerance gives for the pairs tipping point."""
    x, m, n, k = BASE["x"], BASE["m"], BASE["n"], BASE["k"]
    phi = phi_star(x, m, n, k, 2, tol=tol)
    r = largest_fixed_point(x, m, n, k, 2, phi)
    return dict(tol=tol, phi_star=phi, r_tip=r, F_at_r={str(c): f(c, r, phi) for c in GEOS})


def build(out=OUT):
    x, m, n, k = BASE["x"], BASE["m"], BASE["n"], BASE["k"]
    tips = {}
    for c in GEOS:
        phi0 = phi_star(x, m, n, k, c, tol=1e-6)        # start next to the tangency
        r0 = largest_fixed_point(x, m, n, k, c, phi0)
        tips[c] = tangency(c, phi0, r0)
    cf = phi_star_closed_form(x, m, n, k)

    F_at_pairs = at(2, tips)
    F_at_spread = at(4, tips)
    res = dict(
        setting=BASE,
        tipping_points={str(c): dict(geography=GEOS[c], **t) for c, t in tips.items()},
        closed_form_phi_star=cf,
        F_at_pairs_tip=F_at_pairs,
        F_at_spread_tip=F_at_spread,
        theorem_b=dict(
            coloc_vs_pairs=dict(hypothesis=F_at_pairs["1"] > tips[2]["r_tip"],
                                margin=F_at_pairs["1"] - tips[2]["r_tip"],
                                reversal=tips[1]["phi_star"] > tips[2]["phi_star"]),
            pairs_vs_spread=dict(hypothesis=F_at_spread["2"] > tips[4]["r_tip"],
                                 margin=F_at_spread["2"] - tips[4]["r_tip"],
                                 reversal=tips[2]["phi_star"] > tips[4]["phi_star"]),
            spread_above_pairs_tip=F_at_pairs["4"] > tips[2]["r_tip"],
        ),
        bisection_sensitivity=[bisected(1e-6), bisected(1e-9)],
    )
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w") as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == "__main__":
    r = build()
    for c, t in r["tipping_points"].items():
        print(f"{t['geography']:>10}: phi* = {t['phi_star']:.10f}  r = {t['r_tip']:.7f}  p = {t['p_tip']:.7f}")
    print("at pairs tip:", {g: round(v, 6) for g, v in r["F_at_pairs_tip"].items()})
    print("Theorem B:", json.dumps(r["theorem_b"]))
    for b in r["bisection_sensitivity"]:
        print(f"bisection tol {b['tol']:g}: r = {b['r_tip']:.6f}, F = "
              + ", ".join(f"{GEOS[int(c)]} {v:.6f}" for c, v in b["F_at_r"].items()))
