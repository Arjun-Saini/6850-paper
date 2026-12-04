"""Paper figure 3: the robustness panel, drawn from the R1-R6 result files (run those first).

Six panels for the base case (n = 4, k = 2, x = 0.9, m = --m):
  R1 phi*_c vs capacity CV      R2 phi*_c vs damage delta      R3 phi* for each partition of 4
  R4 phi* over the co-located / pairs / spread mix (simplex)    R5 phi* on cyclic networks vs tree, by alpha
  R6 phi*_c vs spillover rho
A panel whose result file is missing is left blank with a note, so the figure can be drawn as results arrive.

Usage:  python3 final/track_b/code/fig_robustness.py [--m 1] [--results DIR]
        (writes final/track_b/figures/fig_robustness_m{m}.pdf)
"""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.tri as mtri  # noqa: E402
import numpy as np  # noqa: E402

from b3_key_figure import COLORS, MUTED  # noqa: E402  (also applies the shared rcParams)
from robust_core import FIGURES, RESULTS  # noqa: E402

LABEL = {"1": "co-located", "2": "pairs", "4": "spread"}


def load(results, name):
    path = os.path.join(results, name)
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return json.load(fh)


def missing(ax, name):
    ax.text(0.5, 0.5, f"{name}\nnot run yet", ha="center", va="center", color=MUTED, transform=ax.transAxes)
    ax.set_xticks([])
    ax.set_yticks([])


def level_panel(ax, res, m, xlabel, title):
    rows = sorted([r for r in res["curves"] if r["m"] == m], key=lambda r: r["level"])
    for c in ("4", "2", "1"):
        ax.plot([r["level"] for r in rows], [r["phi_star"][c] for r in rows], "o-", ms=2.5,
                color=COLORS[int(c)], label=LABEL[c])
    ax.set_xlabel(xlabel)
    ax.set_title(title, fontsize=8)


def draw(results, m, path):
    fig, ax = plt.subplots(2, 3, figsize=(7.0, 4.4))
    ax = ax.ravel()

    r1 = load(results, "r1_capacity.json")
    level_panel(ax[0], r1, m, "capacity CV", "R1 capacities") if r1 else missing(ax[0], "R1")
    r2 = load(results, "r2_partial_damage.json")
    if r2:
        level_panel(ax[1], r2, m, "damage δ in a hit region", "R2 partial damage")
        ax[1].invert_xaxis()                      # paper's model (delta = 1) on the left, like the others
    else:
        missing(ax[1], "R2")

    r3 = load(results, "r3_unequal_clusters.json")
    if r3:
        row = next(r for r in r3["base_case"] if r["m"] == m)
        keys = list(row["phi_star"])
        eq = {"4": 1, "2+2": 2, "1+1+1+1": 4}          # partition -> number of clusters c
        cols = [COLORS[eq[kk]] if kk in eq else MUTED for kk in keys]
        ax[2].bar(range(len(keys)), [row["phi_star"][kk] for kk in keys], color=cols)
        ax[2].set_xticks(range(len(keys)))
        ax[2].set_xticklabels(keys, rotation=30)
        ax[2].set_xlabel("cluster sizes")
        ax[2].set_title("R3 unequal clusters", fontsize=8)
    else:
        missing(ax[2], "R3")

    r4 = load(results, "r4_mixed_geographies.json")
    if r4:
        rr = [r for r in r4["grid"] if r["m"] == m]
        # barycentric -> 2D: co-located at (0, 0), spread at (1, 0), pairs at (1/2, sqrt(3)/2)
        px = np.array([r["w4"] + 0.5 * r["w2"] for r in rr])
        py = np.array([np.sqrt(3) / 2 * r["w2"] for r in rr])
        tc = ax[3].tricontourf(mtri.Triangulation(px, py), [r["phi_star"] for r in rr], levels=12, cmap="viridis")
        fig.colorbar(tc, ax=ax[3], shrink=0.8, label="φ*")
        for (xx, yy, lab) in [(0, 0, "co-loc."), (1, 0, "spread"), (0.5, np.sqrt(3) / 2, "pairs")]:
            ax[3].annotate(lab, (xx, yy), fontsize=6, ha="center", va="top" if yy == 0 else "bottom")
        ax[3].set_aspect("equal")
        ax[3].axis("off")
        ax[3].set_title("R4 mixed geographies", fontsize=8)
    else:
        missing(ax[3], "R4")

    r5 = load(results, "r5_cycles.json")
    if r5:
        rows = [s for s in r5["summary"] if s["m"] == m]
        labels = ["uniform" if s["alpha"] is None else f"α = {s['alpha']}" for s in rows]
        w = 0.25
        for i, c in enumerate(("4", "2", "1")):
            est = np.array([s["geos"][c]["phi_star_sim"] for s in rows])
            lo = est - np.array([s["geos"][c]["ci_lo"] for s in rows])
            hi = np.array([s["geos"][c]["ci_hi"] for s in rows]) - est
            xs = np.arange(len(rows)) + (i - 1) * w
            ax[4].errorbar(xs, est, yerr=[lo, hi], fmt="o", ms=3, color=COLORS[int(c)], label=LABEL[c])
            ax[4].axhline(rows[0]["geos"][c]["phi_star_tree"], color=COLORS[int(c)], lw=0.6, ls="--")
        ax[4].set_xticks(range(len(rows)))
        ax[4].set_xticklabels(labels, rotation=20)
        ax[4].set_xlabel("supplier popularity (dashed: tree theory)")
        ax[4].set_title("R5 networks with cycles", fontsize=8)
    else:
        missing(ax[4], "R5")

    r6 = load(results, "r6_correlated_shocks.json")
    level_panel(ax[5], r6, m, "spillover ρ to adjacent regions", "R6 correlated shocks") if r6 \
        else missing(ax[5], "R6")

    for a in (ax[0], ax[2], ax[4]):
        if a.has_data():
            a.set_ylabel("tipping point φ*")
    handles, labels = ax[0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.01))
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--m", type=int, default=1)
    ap.add_argument("--results", default=RESULTS)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    out = a.out or os.path.join(FIGURES, f"fig_robustness_m{a.m}.pdf")
    print(draw(a.results, a.m, out))


if __name__ == "__main__":
    main()
