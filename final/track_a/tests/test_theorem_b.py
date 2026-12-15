"""A4: Theorem B's comparison step on the base case and a few other (m, x) for n = 4, k = 2.

Theorem B: if F_X(r_P) > r_P at phi = phi*_pairs (r_P = the pairs tangency point), then phi*_X > phi*_pairs.
Here: whenever the hypothesis holds, the conclusion must hold too."""
from model import F, largest_fixed_point, phi_star

GEO = {"spread": 4, "co-located": 1}


def check(x, m, n=4, k=2):
    phi_p = phi_star(x, m, n, k, 2)
    r_p = largest_fixed_point(x, m, n, k, 2, phi_p)
    out = {}
    for g, c in GEO.items():
        hyp = F(r_p, x, m, n, k, c, phi_p) > r_p
        out[g] = (bool(hyp), phi_star(x, m, n, k, c) > phi_p, r_p)
    return phi_p, out


def test_base_case():
    """Exact tangency (F = r, F' = 1), as in results/theorem_b_base_case.json and Track B's b2_base_case.json.
    The bisection start alone (tol 1e-6) gives r_P = 0.6787, an artifact; see ../CHANGES.md."""
    from theorem_b_base_case import tangency
    phis, r_p, F_at = tangency(0.9, 1)
    assert abs(phis["pairs"] - 0.170541) < 1e-6
    assert abs(r_p - 0.677802) < 1e-6
    assert abs(F_at["spread"] - 0.696428) < 1e-6
    assert abs(F_at["co-located"] - 0.690236) < 1e-6
    assert F_at["spread"] > r_p and F_at["co-located"] > r_p
    assert phis["spread"] > phis["pairs"] and phis["co-located"] > phis["pairs"]


def test_hypothesis_implies_conclusion():
    for m in (1, 2, 3):
        for x in (0.95, 1.0):
            phi_p, out = check(x, m)
            if phi_p == 0:
                continue
            for hyp, concl, r_p in out.values():
                assert r_p > 0
                assert (not hyp) or concl
