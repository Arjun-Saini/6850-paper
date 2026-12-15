"""Robustness checks R1-R4 and R6 (plan.md section 5.5), on the mean-field recursion. R5 (cycles) is r5_cycles.py.

Each check relaxes one assumption and asks whether the reversal survives:

  R1  capacity-weighted coverage: i.i.d. Gamma capacities (mean 1, CV in LEVELS["R1"]), covered iff usable
      capacity >= k - 1/2 (CV = 0 is the paper's model)
  R2  partial regional damage: a hit region knocks out each supplier with probability delta (delta = 1 is the
      paper's model)
  R3  unequal cluster sizes: phi* for every partition of n (e.g. 3+1 vs 2+2)
  R4  mixed geographies across firms: phi* of the population when a share w_c of firms uses c clusters
  R6  spatially correlated shocks: clusters on a ring of adjacent regions, spillover rho to neighbors at the
      same marginal hit probability (rho = 0 is the paper's model)

R1, R2 and R6 output (a) base-case curves of phi*_c against the level (n = 4, k = 2, x = 0.9, m = 1 and 2) and
(b) the full B2 grid at a few levels, counting how many of the baseline reversals survive. The baseline level
must reproduce B2: 110 active settings, 72 reversals.

Usage (from the repo root):
  python3 final/track_b/code/robustness.py r1 r2 r3 r4 r6     # writes final/track_b/results/r*.json
  python3 final/track_b/code/robustness.py --quick r1          # tiny smoke run into results/quick/
"""
import argparse
import os
import time
from multiprocessing import Pool

import numpy as np

from robust_core import (BASE, GRID_KW, MS, NS, RESULTS, XS, base_curves, divisors, equal, grid_sweep,
                         partitions, phi_star, phi_star_mixture, reversal_summary, save_json)

# relaxation levels; the first entry of each is the paper's model
LEVELS = {
    "R1": dict(curve=[0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0], grid=[0.0, 0.1, 0.25, 0.5, 1.0]),
    "R2": dict(curve=[1.0, 0.98, 0.95, 0.9, 0.85, 0.8, 0.75, 0.7, 0.6, 0.5], grid=[1.0, 0.95, 0.9, 0.8, 0.6]),
    "R6": dict(curve=[0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0], grid=[0.0, 0.25, 0.5, 1.0]),
}
QUICK_SETTINGS = [(4, 2, 1, 0.9), (4, 2, 2, 0.9), (6, 3, 2, 0.95), (2, 2, 1, 1.0)]
FILES = {"R1": "r1_capacity.json", "R2": "r2_partial_damage.json", "R3": "r3_unequal_clusters.json",
         "R4": "r4_mixed_geographies.json", "R6": "r6_correlated_shocks.json"}
WHAT = {"R1": "capacity CV", "R2": "delta (damage in a hit region)", "R6": "rho (spillover to neighbors)"}


def run_level_check(name, quick, out_dir):
    lv = LEVELS[name]
    curve_levels = lv["curve"][:3] if quick else lv["curve"]
    grid_levels = lv["grid"][:2] if quick else lv["grid"]
    curves = base_curves(curve_levels, GRID_KW[name])
    rows, summary = grid_sweep(name, grid_levels, settings=QUICK_SETTINGS if quick else None)
    return dict(check=name, level_is=WHAT[name], base=BASE, curves=curves, grid_summary=summary, grid=rows)


def _r3_row(setting):
    n, k, m, x = setting
    ps = {"+".join(map(str, P)): phi_star(P, k, m, x) for P in partitions(n)}
    eq = {"+".join(map(str, equal(n, c))): c for c in divisors(n)}
    worst = min(ps, key=ps.get)
    eq_inter = [key for key, c in eq.items() if 1 < c < n]
    unequal = [key for key in ps if key not in eq]
    ext_min = min(ps[str(n)], ps["+".join(["1"] * n)])
    return dict(
        n=n, k=k, m=m, x=x, phi_star=ps, active=max(ps.values()) > 0,
        worst=worst, worst_is_equal=worst in eq,
        unequal_below_extremes=[u for u in unequal if ps[u] < ext_min - 1e-4],
        equal_reversal=reversal_summary({c: ps[key] for key, c in eq.items()})["reversal"],
        one_moved_below_together=ps[f"{n - 1}+1"] < ps[str(n)],
        unequal_worse_than_equal_intermediates=bool(eq_inter) and any(
            ps[u] < min(ps[e] for e in eq_inter) - 1e-4 for u in unequal))


def r3(quick):
    """phi* for every partition of n. For each setting: which partition is worst, and is any unequal split
    worse than every equal intermediate split?"""
    ns = (4,) if quick else (4, 6, 8)
    settings = [(n, k, m, x) for n in ns for k in range(2, n + 1) for m in MS for x in XS]
    if quick:
        settings = [s for s in settings if s[1] == 2 and s[3] == 0.9]
    with Pool(os.cpu_count()) as pool:
        rows = pool.map(_r3_row, settings, chunksize=2)
    act = [r for r in rows if r["active"]]
    summary = dict(settings=len(rows), active=len(act),
                   some_unequal_below_both_extremes=sum(bool(r["unequal_below_extremes"]) for r in act),
                   one_moved_below_together=sum(r["one_moved_below_together"] for r in act),
                   worst_is_unequal=sum(not r["worst_is_equal"] for r in act),
                   unequal_worse_than_equal_intermediates=sum(r["unequal_worse_than_equal_intermediates"]
                                                              for r in act))
    base = [r for r in rows if (r["n"], r["k"], r["x"]) == (4, 2, 0.9)]
    return dict(check="R3", summary=summary, base_case=base, grid=rows)


def simplex(step):
    """(w1, w2, w4) on the simplex with the given step."""
    K = int(round(1 / step))
    return [(i / K, j / K, (K - i - j) / K) for i in range(K + 1) for j in range(K + 1 - i)]


def r4(quick):
    """phi* of the population for every mix of co-located / pairs / spread firms (n = 4, k = 2, x = 0.9)."""
    n, k, x = BASE["n"], BASE["k"], BASE["x"]
    pts = simplex(0.5 if quick else 0.05)
    rows = []
    for m in (1, 2):
        for w1, w2, w4 in pts:
            ps = phi_star_mixture({1: w1, 2: w2, 4: w4}, n, k, m, x)
            rows.append(dict(m=m, w1=w1, w2=w2, w4=w4, phi_star=ps))
    summary = []
    for m in (1, 2):
        rr = [r for r in rows if r["m"] == m]
        corners = {c: next(r["phi_star"] for r in rr if r[f"w{c}"] == 1.0) for c in (1, 2, 4)}
        worst = min(rr, key=lambda r: r["phi_star"])
        # along the co-located -> spread edge (no pairs firms): is any mix worse than both pure geographies?
        edge = [r for r in rr if r["w2"] == 0.0]
        summary.append(dict(m=m, pure=corners, worst_mix=dict(w1=worst["w1"], w2=worst["w2"], w4=worst["w4"],
                                                              phi_star=worst["phi_star"]),
                            coloc_spread_edge_min=min(r["phi_star"] for r in edge),
                            mixes_below_both_extremes=sum(r["phi_star"] < min(corners[1], corners[4]) - 1e-4
                                                          for r in rr)))
    return dict(check="R4", base=BASE, summary=summary, grid=rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("checks", nargs="*", default=["r1", "r2", "r3", "r4", "r6"])
    ap.add_argument("--quick", action="store_true", help="tiny smoke run, written to results/quick/")
    ap.add_argument("--out", default=None, help="output directory (default results/ or results/quick/)")
    a = ap.parse_args(argv)
    out_dir = a.out or (os.path.join(RESULTS, "quick") if a.quick else RESULTS)
    for ch in [c.upper() for c in a.checks]:
        t0 = time.time()
        if ch in ("R1", "R2", "R6"):
            res = run_level_check(ch, a.quick, out_dir)
        elif ch == "R3":
            res = r3(a.quick)
        elif ch == "R4":
            res = r4(a.quick)
        else:
            raise SystemExit(f"unknown check {ch} (R5 is r5_cycles.py)")
        res["runtime_s"] = round(time.time() - t0, 1)
        res["quick"] = a.quick
        path = save_json(res, FILES[ch], out_dir)
        print(f"{ch}: {res['runtime_s']} s -> {path}")
        for s in (res.get("grid_summary") or ([res["summary"]] if isinstance(res["summary"], dict)
                                              else res["summary"])):
            print("   ", s)


if __name__ == "__main__":
    np.seterr(all="ignore")
    main()
