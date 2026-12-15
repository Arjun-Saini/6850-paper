"""Shared engine for the robustness checks R1-R6 (plan.md section 5.5).

One input of one firm has n suppliers split into clusters of sizes `sizes` (sum n), each cluster in its own
region. A shock hits regions; a supplier in a hit region is knocked out with probability `delta` (delta = 1 is
the paper's all-or-nothing shock, R2), otherwise it is usable with probability p = x r. With U suppliers in
unhit clusters and H in hit ones, the usable count is Bin(U, p) + Bin(H, (1 - delta) p), and the input is
covered with probability q_j given j usable suppliers (q_j = 1[j >= k] is the paper's hard threshold; R1
replaces it). Shocks to clusters are independent with probability phi each, or spatially correlated on a
ring (R6). Clusters of unequal size are R3. So

  G(p; phi) = sum_{(U, H)} P_phi(U, H) sum_j P[Bin(U, p) + Bin(H, (1 - delta) p) = j] q_j,
  F(r; phi) = G(x r; phi)^m,

and phi* is the largest phi with a positive fixed point of F, as in exploratory/code/model.py. With
sizes = (n/c,)*c, delta = 1, the hard threshold and independent shocks this is exactly model.F
(tests/test_robustness.py checks this).

The grid of the B2 scan and the reversal tolerance are reused, so the baseline row of each grid sweep must
reproduce B2's 110 active settings and 72 reversals.
"""
import os
import sys
from functools import lru_cache
from itertools import combinations
from multiprocessing import Pool

import numpy as np
from scipy.optimize import brentq
from scipy.special import gammaincc
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
RESULTS = os.path.join(HERE, "..", "results")
FIGURES = os.path.join(HERE, "..", "figures")
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "exploratory", "code"))

# grid of the B2 scan (exploratory trap scan), k >= 2
NS, MS, XS = (2, 4, 6, 8), (1, 2, 3), (0.6, 0.7, 0.8, 0.9, 0.95, 1.0)
REV_TOL = 1e-4                      # reversal tolerance, as in model.refinement_violations and B2
PHI_TOL = 1e-6                      # phi* bisection tolerance (enough for counts at REV_TOL)
R_GRID = np.linspace(1e-4, 1.0, 4001)
BASE = dict(n=4, k=2, x=0.9)        # base case of the paper; robustness curves are drawn for m = 1 and 2


def divisors(n):
    return [c for c in range(1, n + 1) if n % c == 0]


def equal(n, c):
    return (n // c,) * c


def grid_settings(k_min=2):
    return [(n, k, m, x) for n in NS for k in range(k_min, n + 1) for m in MS for x in XS]


# ------------------------------------------------------------------ coverage given (U, H)
def step_q(k, n):
    """The paper's hard threshold: covered iff at least k usable suppliers."""
    return (np.arange(n + 1) >= k).astype(float)


def capacity_q(k, n, cv, theta=None):
    """R1: i.i.d. Gamma capacities with mean 1 and coefficient of variation cv; covered iff total usable
    capacity >= theta. theta defaults to k - 1/2, so cv -> 0 recovers the hard threshold at k."""
    theta = k - 0.5 if theta is None else theta
    if cv == 0:
        return (np.arange(n + 1) >= theta).astype(float)
    a = 1.0 / cv**2                                  # shape; sum of j capacities ~ Gamma(j a, scale 1/a)
    j = np.arange(n + 1)
    q = np.zeros(n + 1)
    q[1:] = gammaincc(j[1:] * a, theta * a)
    return q


def count_pmf(U, H, p, delta):
    """P[Bin(U, p) + Bin(H, (1 - delta) p) = j] for j = 0..U+H, vectorized over p (rows j)."""
    p = np.asarray(p, dtype=float)
    a = binom.pmf(np.arange(U + 1)[:, None], U, p[None, :])
    if H == 0 or delta >= 1.0:
        return a
    b = binom.pmf(np.arange(H + 1)[:, None], H, (1.0 - delta) * p[None, :])
    out = np.zeros((U + H + 1, p.size))
    for i in range(U + 1):
        out[i:i + H + 1] += a[i] * b
    return out


# ------------------------------------------------------------------ shock models: distribution of (U, H)
def uh_independent(sizes, phi):
    """Each cluster's region hit independently with probability phi."""
    dist = {(0, 0): 1.0}
    for b in sizes:
        nxt = {}
        for (U, H), w in dist.items():
            nxt[(U + b, H)] = nxt.get((U + b, H), 0.0) + w * (1.0 - phi)
            nxt[(U, H + b)] = nxt.get((U, H + b), 0.0) + w * phi
        dist = nxt
    return dist


def ring_neighbors(c):
    if c == 1:
        return [[]]
    if c == 2:
        return [[1], [0]]
    return [[(i - 1) % c, (i + 1) % c] for i in range(c)]


def ring_marginal(pi, rho, c):
    """Marginal hit probability of one region under the ring model."""
    deg = len(ring_neighbors(c)[0])
    return 1.0 - (1.0 - pi) * (1.0 - pi * rho) ** deg


def ring_pi(phi, rho, c):
    """Epicenter probability that gives marginal hit probability phi."""
    if phi <= 0:
        return 0.0
    if phi >= 1:
        return 1.0
    return brentq(lambda pi: ring_marginal(pi, rho, c) - phi, 0.0, 1.0, xtol=1e-15)


def uh_ring(sizes, phi, rho):
    """R6: clusters sit in adjacent regions on a ring. Each region is an epicenter independently with
    probability pi; an epicenter also hits each neighbor with probability rho. pi is set so that every
    region's marginal hit probability is phi, so only the correlation differs from uh_independent."""
    c = len(sizes)
    nb = ring_neighbors(c)
    pi = ring_pi(phi, rho, c)
    dist = {}
    for e in range(c + 1):
        for E in combinations(range(c), e):
            w = pi**e * (1.0 - pi) ** (c - e)
            if w == 0.0:
                continue
            Es = set(E)
            sub = {(0, sum(sizes[i] for i in E)): w}
            for j in range(c):
                if j in Es:
                    continue
                hj = 1.0 - (1.0 - rho) ** sum(1 for i in nb[j] if i in Es)
                nxt = {}
                for (U, H), v in sub.items():
                    nxt[(U + sizes[j], H)] = nxt.get((U + sizes[j], H), 0.0) + v * (1.0 - hj)
                    nxt[(U, H + sizes[j])] = nxt.get((U, H + sizes[j]), 0.0) + v * hj
                sub = nxt
            for key, v in sub.items():
                dist[key] = dist.get(key, 0.0) + v
    return dist


# ------------------------------------------------------------------ geography -> F(r; phi)
def make_G(sizes, k, delta=1.0, q=None, rho=None):
    """Input coverage p -> G(p; phi) for one geography. Returns G(p, phi)."""
    sizes = tuple(int(b) for b in sizes)
    n = sum(sizes)
    q = step_q(k, n) if q is None else np.asarray(q, dtype=float)

    def G(p, phi):
        dist = uh_independent(sizes, phi) if rho is None else uh_ring(sizes, phi, rho)
        p = np.atleast_1d(np.asarray(p, dtype=float))
        tot = np.zeros(p.size)
        for (U, H), w in dist.items():
            if w == 0.0:
                continue
            pm = count_pmf(U, H, p, delta)
            tot += w * (q[:pm.shape[0]] @ pm)       # pm has U + 1 rows when the hit suppliers are all lost
        return tot
    return G


def largest_fp(Fr):
    """Largest root of F(r) = r on (0, 1] for a vectorized F; 0 if the network collapses."""
    g = Fr(R_GRID) - R_GRID
    pos = np.flatnonzero(g >= 0)
    if len(pos) == 0:
        return 0.0
    i = pos[-1]
    if i == len(R_GRID) - 1:
        return 1.0
    lo, hi = R_GRID[i], R_GRID[i + 1]
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if Fr(np.array([mid]))[0] - mid >= 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def phi_star_of(make_F, tol=PHI_TOL):
    """Largest phi in [0, 1] with a positive fixed point; make_F(phi) returns r -> F(r; phi)."""
    if largest_fp(make_F(0.0)) == 0:
        return 0.0
    if largest_fp(make_F(1.0)) > 0:
        return 1.0
    lo, hi = 0.0, 1.0
    while hi - lo > tol:
        mid = 0.5 * (lo + hi)
        if largest_fp(make_F(mid)) > 0:
            lo = mid
        else:
            hi = mid
    return lo


def phi_star(sizes, k, m, x, delta=1.0, q=None, rho=None, tol=PHI_TOL):
    G = make_G(sizes, k, delta, q, rho)
    return phi_star_of(lambda phi: (lambda r: G(x * r, phi) ** m), tol)


def phi_star_mixture(weights, n, k, m, x, tol=PHI_TOL):
    """R4: a fraction weights[c] of firms uses c equal clusters; suppliers are drawn from the whole population,
    so the mean reliability solves rbar = sum_c w_c G_c(x rbar)^m."""
    Gs = [(w, make_G(equal(n, c), k)) for c, w in weights.items() if w > 0]
    return phi_star_of(lambda phi: (lambda r: sum(w * G(x * r, phi) ** m for w, G in Gs)), tol)


# ------------------------------------------------------------------ reversal bookkeeping (as in B2)
def reversal_summary(ps):
    """ps: {c: phi*_c} for the equal-cluster geographies of one setting."""
    cs = sorted(ps)
    n = cs[-1]
    pairs = [(c, c2) for c in cs for c2 in cs if c < c2 and c2 % c == 0 and ps[c] > ps[c2] + REV_TOL]
    interior = [c for c in cs[1:-1] if ps[c] < min(ps[1], ps[n]) - REV_TOL]
    return dict(active=max(ps.values()) > 0, reversal=bool(pairs), reversal_pairs=pairs,
                interior_worst=interior)


def _grid_job(args):
    (n, k, m, x), kw_fn_name, level = args
    kw = GRID_KW[kw_fn_name](level, n, k)
    ps = {c: phi_star(equal(n, c), k, m, x, **kw) for c in divisors(n)}
    return dict(n=n, k=k, m=m, x=x, level=level, phi_star={str(c): v for c, v in ps.items()},
                **reversal_summary(ps))


# per-check keyword builders, by name so the Pool can pickle the jobs
GRID_KW = {
    "R1": lambda cv, n, k: dict(q=capacity_q(k, n, cv)),
    "R2": lambda delta, n, k: dict(delta=delta),
    "R6": lambda rho, n, k: dict(rho=rho),
}


def grid_sweep(name, levels, settings=None, processes=None):
    """phi*_c for every equal-cluster geography of every grid setting, at every level of the relaxation.
    Returns rows and a per-level summary that compares against the level-0 (baseline) reversals."""
    settings = grid_settings() if settings is None else settings
    jobs = [(st, name, lv) for lv in levels for st in settings]
    with Pool(processes or os.cpu_count()) as pool:
        rows = pool.map(_grid_job, jobs, chunksize=4)
    base = {(r["n"], r["k"], r["m"], r["x"]) for r in rows if r["level"] == levels[0] and r["reversal"]}
    summary = []
    for lv in levels:
        rr = [r for r in rows if r["level"] == lv]
        rev = {(r["n"], r["k"], r["m"], r["x"]) for r in rr if r["reversal"]}
        summary.append(dict(level=lv, settings=len(rr), active=sum(r["active"] for r in rr),
                            reversal=len(rev), baseline_reversals_kept=len(rev & base),
                            new_reversals=len(rev - base),
                            interior_worst=sum(bool(r["interior_worst"]) for r in rr)))
    return rows, summary


def base_curves(levels, kw_fn, ms=(1, 2), geos=None):
    """phi*_c against the relaxation level in the base case (n = 4, k = 2, x = 0.9)."""
    n, k, x = BASE["n"], BASE["k"], BASE["x"]
    geos = divisors(n) if geos is None else geos
    out = []
    for m in ms:
        for lv in levels:
            kw = kw_fn(lv, n, k)
            ps = {c: phi_star(equal(n, c), k, m, x, **kw) for c in geos}
            out.append(dict(m=m, level=lv, phi_star={str(c): v for c, v in ps.items()}, **reversal_summary(ps)))
    return out


@lru_cache(maxsize=None)
def partitions(n, max_part=None):
    """Integer partitions of n as non-increasing tuples."""
    max_part = n if max_part is None else max_part
    if n == 0:
        return ((),)
    out = []
    for first in range(min(n, max_part), 0, -1):
        for rest in partitions(n - first, first):
            out.append((first,) + rest)
    return tuple(out)


def save_json(obj, name, out_dir=RESULTS):
    import json
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, name)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, default=lambda o: o.item() if isinstance(o, np.generic) else str(o))
    return path
