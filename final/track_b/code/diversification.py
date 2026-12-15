"""Does spreading suppliers across regions help? Two outcomes, measured for every layout:

  working share   rho(phi): share of all firms still producing after a shock of size phi
  collapse point  phi*: the largest shock the network survives

A layout is a tuple of cluster sizes, one region per cluster: (12,) is everyone together, (6, 6) is two regions,
(1,) * 12 is fully spread. Four experiments (README, "Diversification experiments"):

  curves   the main setting (n = 12, k = 4, m = 1, x = 0.9): rho against phi, solved and simulated
  map      over (k, m): does a partial split help in moderate shocks, and does it collapse earlier?
  amount   how much to diversify: move suppliers to a second region one at a time, or use more regions
  damage   the curves and the map again when a hit region loses only a share delta of its suppliers

"Moderate" always means half of the earlier of the two collapse points being compared (the map also reports a
quarter and three quarters). Simulated networks are the cyclic networks of R5 with uniform supplier choice.

Usage (from the repo root):  python3 final/track_b/code/diversification.py      # ~5 min, writes diversification.json
"""
import os
import time
from multiprocessing import Pool

import numpy as np

from robust_core import divisors, equal, largest_fp, make_G, phi_star, save_json
from run_experiments import nested_hit
from simulate import _draw_distinct

MAIN = dict(n=12, k=4, m=1, x=0.9)
LAYOUTS = [1, 2, 4, 12]                       # number of regions shown in the main figure
SIM = dict(N=50_000, G=1_000, nets=10)        # 50 firms per region
DELTAS = [1.0, 0.9, 0.8, 0.6]
TOL = 1e-4
FRACTIONS = [0.25, 0.5, 0.75]


def working_share(sizes, k, m, x, phi, delta=1.0):
    """Share of all firms working after a shock phi. Firms themselves are knocked out with probability phi delta."""
    G = make_G(sizes, k, delta)
    return (1.0 - phi * delta) * largest_fp(lambda r: G(x * r, phi) ** m)


# ------------------------------------------------------------------ simulation
def simulate_share(job):
    """One cyclic network: the largest self-consistent working set when exactly phi G regions are hit."""
    sizes, k, m, x, phi, delta, seed = (job[a] for a in ("sizes", "k", "m", "x", "phi", "delta", "seed"))
    N, G = SIM["N"], SIM["G"]
    rng = np.random.default_rng([seed, 7])
    region = rng.permutation(np.repeat(np.arange(G), N // G))
    order = np.argsort(region, kind="stable")
    counts = np.bincount(region, minlength=G)
    starts = np.concatenate(([0], np.cumsum(counts)[:-1]))
    sup = np.concatenate([np.stack([_draw_distinct(rng, starts, counts, None, order, rng.integers(G, size=N), b)
                                    for _ in range(m)], axis=1) for b in sizes], axis=2)
    ok = rng.random(sup.shape) < x
    hit = nested_hit(seed, int(round(phi * G)), G)
    up = ~(hit[region] & (rng.random(N) < delta))
    alive = up.copy()
    while True:
        new = up & ((alive[sup] & ok).sum(axis=2) >= k).all(axis=1)
        if (new == alive).all():
            return dict(job, share=float(alive.mean()))
        alive = new


def curves(pool, delta, phis, sim_phis):
    n, k, m, x = (MAIN[a] for a in ("n", "k", "m", "x"))
    out = []
    for c in LAYOUTS:
        sizes = equal(n, c)
        out.append(dict(c=c, phi_star=phi_star(sizes, k, m, x, delta=delta), phi=phis.tolist(),
                        share=pool.starmap(working_share, [(sizes, k, m, x, f, delta) for f in phis])))
    jobs = [dict(sizes=equal(n, c), k=k, m=m, x=x, phi=f, delta=delta, seed=s, c=c)
            for c in LAYOUTS for f in sim_phis for s in range(SIM["nets"])]
    runs = pool.map(simulate_share, jobs, chunksize=1)
    sim = []
    for row in out:
        for f in sim_phis:
            v = [r["share"] for r in runs if r["c"] == row["c"] and r["phi"] == f]
            theory = working_share(equal(n, row["c"]), k, m, x, round(f * SIM["G"]) / SIM["G"], delta)
            sim.append(dict(c=row["c"], phi=f, median=float(np.median(v)), lo=min(v), hi=max(v), theory=theory))
    return dict(delta=delta, theory=out, sim=sim)


# ------------------------------------------------------------------ map
def compare(job):
    """One setting: every layout against keeping all suppliers together."""
    n, k, m, x, delta = job
    ps = {c: phi_star(equal(n, c), k, m, x, delta=delta) for c in divisors(n)}
    if ps[1] <= 0.005:                        # the together network barely survives any shock: nothing to compare
        return None
    rows = []
    for c in divisors(n)[1:]:
        gain = {}
        for f in FRACTIONS:
            phi = f * min(ps[1], ps[c])
            gain[str(f)] = (working_share(equal(n, c), k, m, x, phi, delta)
                            - working_share((n,), k, m, x, phi, delta))
        rows.append(dict(c=c, phi_star=ps[c], d_phi_star=ps[c] - ps[1], gain=gain,
                         kind={f: classify(g, ps[c] - ps[1]) for f, g in gain.items()}))
    return dict(n=n, k=k, m=m, x=x, delta=delta, phi_star_together=ps[1], layouts=rows)


def classify(gain, d_phi_star):
    if gain >= -TOL:
        return "helps" if d_phi_star >= -TOL else "tradeoff"
    return "hurts" if d_phi_star < -TOL else "hurts small shocks only"


def summarize(rows, name):
    out = dict(name=name, settings=len(rows))
    for group, keep in (("partial", lambda r, l: l["c"] < r["n"]), ("two_regions", lambda r, l: l["c"] == 2),
                        ("fully_spread", lambda r, l: l["c"] == r["n"])):
        ls = [l for r in rows for l in r["layouts"] if keep(r, l)]
        out[group] = {f: {kind: sum(l["kind"][f] == kind for l in ls)
                          for kind in ("helps", "tradeoff", "hurts", "hurts small shocks only")}
                      for f in map(str, FRACTIONS)}
    return out


# ------------------------------------------------------------------ amount
def amount_row(job):
    m, name, level, sizes = job
    k, x = MAIN["k"], MAIN["x"]
    return dict(m=m, sweep=name, level=level, sizes=sizes, phi_star=phi_star(sizes, k, m, x))


def amount(pool):
    n, k, x = MAIN["n"], MAIN["k"], MAIN["x"]
    jobs = []
    for m in (1, 2):
        jobs += [(m, "moved", j, (n - j, j) if j else (n,)) for j in range(n // 2 + 1)]
        jobs += [(m, "regions", c, equal(n, c)) for c in divisors(n)]
    rows = pool.map(amount_row, jobs, chunksize=1)
    for m in (1, 2):                          # one common moderate shock per m, so layouts are comparable
        rr = [r for r in rows if r["m"] == m]
        phi = 0.5 * min(r["phi_star"] for r in rr)
        for r in rr:
            r.update(phi=phi, share=working_share(r["sizes"], k, m, x, phi))
    return rows


def main():
    t0 = time.time()
    grids = {"n=12, x=0.9": (12, 0.9, 1.0), "n=12, x=0.7": (12, 0.7, 1.0), "n=12, x=1.0": (12, 1.0, 1.0),
             "n=8, x=0.9": (8, 0.9, 1.0)}
    grids.update({f"n=12, x=0.9, delta={d}": (12, 0.9, d) for d in DELTAS[1:]})
    with Pool(os.cpu_count()) as pool:
        phis = np.linspace(0.0, 0.5, 251)
        sim_phis = [round(v, 3) for v in np.arange(0.0, 0.48, 0.04)]
        res = dict(main=MAIN, sim=SIM, curves=[curves(pool, 1.0, phis, sim_phis),
                                               curves(pool, 0.8, np.linspace(0.0, 0.7, 281),
                                                      [round(v, 3) for v in np.arange(0.0, 0.7, 0.06)])])
        print(f"curves {time.time() - t0:.0f} s", flush=True)
        res["amount"] = amount(pool)
        print(f"amount {time.time() - t0:.0f} s", flush=True)
        res["map"], res["summary"] = {}, []
        for name, (n, x, d) in grids.items():
            rows = [r for r in pool.map(compare, [(n, k, m, x, d) for m in range(1, 5) for k in range(1, n)],
                                        chunksize=1) if r]
            res["map"][name] = rows
            res["summary"].append(summarize(rows, name))
            print(f"map {name} {time.time() - t0:.0f} s", flush=True)
    res["runtime_s"] = round(time.time() - t0, 1)
    print(save_json(res, "diversification.json"))


if __name__ == "__main__":
    main()
