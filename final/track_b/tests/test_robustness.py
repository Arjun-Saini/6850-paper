"""Checks for the robustness engine: every relaxation at its baseline level is the paper's model."""
import numpy as np
import pytest

from model import F, phi_star as model_phi_star
from robust_core import (capacity_q, count_pmf, divisors, equal, make_G, partitions, phi_star,
                         phi_star_mixture, ring_marginal, ring_pi, step_q, uh_independent, uh_ring)

P = np.linspace(0.01, 0.99, 15)


@pytest.mark.parametrize("n,k", [(4, 2), (6, 3), (8, 2)])
def test_engine_matches_model_F(n, k):
    for c in divisors(n):
        G = make_G(equal(n, c), k)
        for phi in (0.0, 0.2, 0.6):
            np.testing.assert_allclose(G(0.9 * P, phi), F(P, 0.9, 1, n, k, c, phi), atol=1e-13)


def test_phi_star_matches_model():
    for c in (1, 2, 4):
        assert phi_star(equal(4, c), 2, 2, 0.9) == pytest.approx(model_phi_star(0.9, 2, 4, 2, c), abs=2e-6)


def test_count_pmf_sums_to_one_and_delta1_drops_hit():
    pm = count_pmf(3, 2, P, 0.4)
    np.testing.assert_allclose(pm.sum(axis=0), 1.0, atol=1e-13)
    np.testing.assert_allclose(count_pmf(3, 2, P, 1.0), count_pmf(3, 0, P, 0.0), atol=1e-15)


def test_r1_cv0_is_hard_threshold_and_q_monotone():
    np.testing.assert_array_equal(capacity_q(2, 4, 0.0), step_q(2, 4))
    q = capacity_q(2, 4, 0.01)
    np.testing.assert_allclose(q, step_q(2, 4), atol=1e-12)
    for cv in (0.25, 1.0):
        assert np.all(np.diff(capacity_q(2, 4, cv)) >= 0)


def test_r2_delta_below_one_helps():
    G1, Gd = make_G((2, 2), 2), make_G((2, 2), 2, delta=0.7)
    assert np.all(Gd(P, 0.3) >= G1(P, 0.3) - 1e-15)


def test_r6_rho0_is_independent_and_marginal():
    for sizes in [(4,), (2, 2), (1, 1, 1, 1)]:
        a, b = uh_independent(sizes, 0.3), uh_ring(sizes, 0.3, 0.0)
        assert set(a) == set(b) and all(a[key] == pytest.approx(b[key], abs=1e-12) for key in a)
    for c in (2, 3, 4):
        for rho in (0.3, 1.0):
            assert ring_marginal(ring_pi(0.2, rho, c), rho, c) == pytest.approx(0.2, abs=1e-12)
            d = uh_ring((1,) * c, 0.2, rho)
            assert sum(d.values()) == pytest.approx(1.0, abs=1e-12)
            assert sum(w * H for (U, H), w in d.items()) / c == pytest.approx(0.2, abs=1e-12)


def test_r3_partitions():
    assert partitions(4) == ((4,), (3, 1), (2, 2), (2, 1, 1), (1, 1, 1, 1))
    assert len(partitions(8)) == 22


def test_r4_pure_mixture_is_single_geography():
    for c in (1, 2, 4):
        w = {cc: float(cc == c) for cc in (1, 2, 4)}
        assert phi_star_mixture(w, 4, 2, 2, 0.9) == pytest.approx(phi_star(equal(4, c), 2, 2, 0.9), abs=1e-9)


def test_quick_runs_end_to_end(tmp_path):
    """Smoke: every step of run_remaining in quick mode writes its outputs (small networks, few levels)."""
    import json
    import robustness
    import r5_cycles
    import fig_phi_vs_c
    import fig_robustness
    out = str(tmp_path)
    robustness.main(["r1", "r2", "r3", "r4", "r6", "--quick", "--out", out])
    r1 = json.load(open(tmp_path / "r1_capacity.json"))
    base = next(s for s in r1["grid_summary"] if s["level"] == 0.0)
    assert base["reversal"] >= 1                     # the quick settings include the base-case reversal
    r5_cycles.main(["--quick", "--out", out])
    fig_robustness.main(["--results", out, "--out", str(tmp_path / "fig3.pdf")])
    assert (tmp_path / "fig3.pdf").stat().st_size > 0
    rows = fig_phi_vs_c.compute(n=4, ms=(2,), ks=(1, 2))
    fig_phi_vs_c.draw(rows, str(tmp_path / "fig2.pdf"))
    assert (tmp_path / "fig2.pdf").stat().st_size > 0


def test_r5_subset_draw_matches_redrawing():
    """R5's direct draw has the same distribution as simulate._draw_distinct's redraw-until-distinct."""
    from r5_cycles import draw_subsets, subset_table
    from simulate import _draw_distinct
    fit = np.array([5.0, 2.0, 1.0, 1.0, 3.0])
    order, g = np.arange(5), np.zeros(200_000, dtype=np.int64)
    new = draw_subsets(np.random.default_rng(1), subset_table(fit, order, 5, 2), order, 5, g)
    old = _draw_distinct(np.random.default_rng(2), np.array([0]), np.array([5]), np.cumsum(fit), order, g, 2)
    assert (new[:, 0] != new[:, 1]).all()

    def share(picks):
        s = np.sort(picks, axis=1)
        return np.bincount(s[:, 0] * 5 + s[:, 1], minlength=25) / len(s)
    assert np.abs(share(new) - share(old)).max() < 0.006


def test_diversification_working_share():
    """The share of firms working matches the paper's model, and a simulated network matches both."""
    from diversification import simulate_share, working_share
    from model import rho
    for c in (1, 2, 12):
        share = working_share(equal(12, c), 4, 1, 0.9, 0.2)
        assert share == pytest.approx(rho(0.9, 1, 12, 4, c, 0.2), abs=1e-5)
        run = simulate_share(dict(sizes=equal(12, c), k=4, m=1, x=0.9, phi=0.2, delta=1.0, seed=0))
        assert run["share"] == pytest.approx(share, abs=0.01)
