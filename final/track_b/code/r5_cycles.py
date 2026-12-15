"""R5: does the reversal survive on networks with cycles and heavy-tailed supplier popularity?

The exploratory simulator (exploratory/code/simulate.py) builds layered networks, which are trees in the
limit. Here every firm draws its suppliers from the SAME population of N firms, so the directed supplier
graph has cycles (a random directed configuration-style graph). Supplier choice is uniform within a region
(alpha = None) or proportional to a Pareto(alpha) fitness, which gives heavy-tailed in-degree (CNST report
tail exponents near 1.25-1.3). Geography as in the paper: for each of m inputs, c clusters, each in a
uniformly random region, with b = n / c distinct suppliers from that region. Each relationship works with
probability x. A firm works iff its own region is not hit and every input has at least k working
relationships to working suppliers. Starting from all firms working and iterating to convergence gives the
largest self-consistent set (the analogue of the largest fixed point r*).

The tipping point of each network is found as in the exploratory E3/E5 experiments: hit sets are nested in
the number h of hit regions, the network and its relationship coin flips are fixed by the seed, so collapse
(working share < 0.1) is monotone in h and bisection finds the critical h. phi*_sim is the median over
networks of (h - 1/2) / G, with a bootstrap CI; theory is the tree value phi*_c.

Usage (from the repo root):
  python3 final/track_b/code/r5_cycles.py            # writes final/track_b/results/r5_cycles.json
  python3 final/track_b/code/r5_cycles.py --quick    # small networks, results/quick/
"""
import argparse
import os
import time
from itertools import combinations
from multiprocessing import Pool

import numpy as np

import robust_core  # noqa: F401  (puts exploratory/code on sys.path)
from robust_core import RESULTS, divisors, equal, phi_star, reversal_summary, save_json
from run_experiments import nested_hit, threshold_summary
from simulate import _draw_distinct

FULL = dict(N=20000, G=2000, nets=40)       # 10 firms per region, as in E3 / E5
QUICK = dict(N=2000, G=200, nets=4)
ALPHAS = [None, 2.5, 1.5, 1.25]             # None = uniform; 1.25 ~ CNST's tail
CONFIGS = [(m, 4, 2, c) for m in (1, 2) for c in (1, 2, 4)]   # (m, n, k, c), x = 0.9
X = 0.9
COLLAPSE = 0.1


def subset_table(fit, order, size, b):
    """Popularity-weighted b-subsets of every region's `size` firms: (subsets, cumulative probabilities (G, S))."""
    subsets = np.array(list(combinations(range(size), b)))
    w = fit[order].reshape(-1, size)
    w = w / w.max(axis=1, keepdims=True)
    cum = np.cumsum(w[:, subsets].prod(axis=2), axis=1)
    return subsets, cum / cum[:, -1:]


def draw_subsets(rng, table, order, size, g):
    """Distinct suppliers for each firm from its region g, with Pr(set) proportional to the product of fitnesses.

    This is the distribution of simulate._draw_distinct (i.i.d. fitness-weighted draws, redrawn until distinct),
    sampled directly: redrawing practically never ends when one firm holds nearly all of a region's fitness."""
    subsets, cum = table
    pick = (cum[g] <= rng.random(len(g))[:, None]).sum(axis=1)
    return order[(g * size)[:, None] + subsets[np.minimum(pick, len(subsets) - 1)]]


def build(N, G, m, n, k, c, x, alpha, seed):
    """One cyclic network: region of each firm, supplier ids (N, m, n), relationship coin flips (N, m, n)."""
    rng = np.random.default_rng([seed, 0])
    b = n // c
    region = rng.permutation(np.repeat(np.arange(G), N // G))
    fit = None if alpha is None else rng.pareto(alpha, size=N) + 1.0
    order = np.argsort(region, kind="stable")
    counts = np.bincount(region, minlength=G)
    starts = np.concatenate(([0], np.cumsum(counts)[:-1]))
    size = N // G
    table = None if fit is None else subset_table(fit, order, size, b)
    sup = np.empty((N, m, n), dtype=np.int64)
    for i in range(m):
        for j in range(c):
            g = rng.integers(G, size=N)
            sup[:, i, j * b:(j + 1) * b] = (_draw_distinct(rng, starts, counts, None, order, g, b) if table is None
                                            else draw_subsets(rng, table, order, size, g))
    ok = rng.random((N, m, n)) < x
    return region, sup, ok


def working_share(net, hit, k):
    """Largest self-consistent working set when the regions in `hit` are hit."""
    region, sup, ok = net
    up = ~hit[region]
    alive = up.copy()
    while True:
        cov = ((alive[sup] & ok).sum(axis=2) >= k).all(axis=1)
        new = up & cov
        if (new == alive).all():
            return alive.mean()
        alive = new


def critical_hits(job):
    """Smallest number of hit regions that collapses one network (bisection on nested hit sets)."""
    N, G = job["N"], job["G"]
    net = build(N, G, job["m"], job["n"], job["k"], job["c"], job["x"], job["alpha"], job["seed"])

    def collapses(h):
        return working_share(net, nested_hit(job["seed"], h, G), job["k"]) < COLLAPSE

    guess = int(job["guess"] * G)
    lo, hi = max(0, int(0.7 * guess)), min(G, int(np.ceil(1.3 * guess)) + 1)
    while lo > 0 and collapses(lo):
        lo, hi = lo // 2, lo
    while hi < G and not collapses(hi):
        lo, hi = hi, min(G, 2 * hi)
    if lo == 0 and collapses(0):
        hi = 0
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if collapses(mid):
            hi = mid
        else:
            lo = mid
    return dict(job, h_crit=hi)


def run(quick=False, out_dir=None, processes=None):
    P = QUICK if quick else FULL
    alphas = ALPHAS[:2] if quick else ALPHAS
    theory = {(m, n, k, c): phi_star(equal(n, c), k, m, X) for (m, n, k, c) in CONFIGS}
    jobs = [dict(m=m, n=n, k=k, c=c, x=X, alpha=a, N=P["N"], G=P["G"], seed=10_000 * (ai + 1) + s,
                 guess=max(theory[(m, n, k, c)], 0.01))
            for ai, a in enumerate(alphas) for (m, n, k, c) in CONFIGS for s in range(P["nets"])]
    with Pool(processes or os.cpu_count()) as pool:
        nets = pool.map(critical_hits, jobs, chunksize=1)
    summary = []
    for a in alphas:
        for m in sorted({cf[0] for cf in CONFIGS}):
            ps_sim, row = {}, dict(alpha=a, m=m, n=4, k=2, x=X, geos={})
            for (mm, n, k, c) in CONFIGS:
                if mm != m:
                    continue
                rr = [r for r in nets if r["alpha"] == a and (r["m"], r["n"], r["k"], r["c"]) == (m, n, k, c)]
                est, lo, hi = threshold_summary(rr, P["G"])
                ps_sim[c] = est
                row["geos"][str(c)] = dict(phi_star_sim=est, ci_lo=lo, ci_hi=hi,
                                           phi_star_tree=theory[(m, n, k, c)], n_networks=len(rr))
            row.update({f"sim_{key}": v for key, v in reversal_summary(ps_sim).items()})
            row.update({f"tree_{key}": v for key, v in
                        reversal_summary({c: theory[(m, 4, 2, c)] for c in divisors(4)}).items()})
            summary.append(row)
    return dict(check="R5", params=dict(P, alphas=alphas, x=X, collapse=COLLAPSE, configs=CONFIGS),
                summary=summary, networks=nets)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out_dir = a.out or (os.path.join(RESULTS, "quick") if a.quick else RESULTS)
    t0 = time.time()
    res = run(a.quick)
    res["runtime_s"] = round(time.time() - t0, 1)
    res["quick"] = a.quick
    print(f"R5: {res['runtime_s']} s -> {save_json(res, 'r5_cycles.json', out_dir)}")
    for s in res["summary"]:
        print("   ", s["alpha"], s["m"], {c: round(g["phi_star_sim"], 4) for c, g in s["geos"].items()},
              "reversal:", s["sim_reversal"])


if __name__ == "__main__":
    main()
