"""Paper figure 2: tipping point phi*_c against the number of supplier clusters c (extends exploratory Fig. 2c).

n = 12 suppliers per input (c in 1, 2, 3, 4, 6, 12), x = 0.9, one line per k, one panel per m. With k = 1 the
line rises in c (Claim 3: spreading never hurts); with k >= 2 an intermediate c can dip below both ends.

Usage:  python3 final/track_b/code/fig_phi_vs_c.py
        (writes final/track_b/figures/fig_phi_vs_c.pdf and final/track_b/results/fig_phi_vs_c.json)
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from b3_key_figure import INK, MUTED  # noqa: E402,F401  (also applies the shared rcParams)
from robust_core import FIGURES, RESULTS, divisors, equal, phi_star, reversal_summary, save_json  # noqa: E402

N, X, MS, KS = 12, 0.9, (1, 2), (1, 2, 3, 4)
K_COLORS = {1: "#9b9a92", 2: "#eb6834", 3: "#2a78d6", 4: "#1baf7a"}


def compute(n=N, x=X, ms=MS, ks=KS):
    rows = []
    for m in ms:
        for k in ks:
            ps = {c: phi_star(equal(n, c), k, m, x) for c in divisors(n)}
            rows.append(dict(n=n, x=x, m=m, k=k, phi_star={str(c): v for c, v in ps.items()},
                             **reversal_summary(ps)))
    return rows


def draw(rows, path):
    ms = sorted({r["m"] for r in rows})
    fig, axes = plt.subplots(1, len(ms), figsize=(6.0, 2.4), sharey=True)
    axes = [axes] if len(ms) == 1 else axes
    for ax, m in zip(axes, ms):
        for r in [r for r in rows if r["m"] == m]:
            cs = sorted(int(c) for c in r["phi_star"])
            ax.plot(range(len(cs)), [r["phi_star"][str(c)] for c in cs], "o-", ms=3, color=K_COLORS.get(r["k"]),
                    label=f"k = {r['k']}")
        ax.set_xticks(range(len(cs)))
        ax.set_xticklabels(cs)
        ax.set_xlabel("supplier clusters c")
        ax.set_title(f"m = {m}", fontsize=8)
    axes[0].set_ylabel("tipping point φ*")
    axes[-1].legend(loc="best")
    fig.tight_layout()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path)
    plt.close(fig)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-fig", default=os.path.join(FIGURES, "fig_phi_vs_c.pdf"))
    ap.add_argument("--out-dir", default=RESULTS)
    a = ap.parse_args(argv)
    rows = compute()
    save_json(dict(rows=rows), "fig_phi_vs_c.json", a.out_dir)
    draw(rows, a.out_fig)
    for r in rows:
        print(r["m"], r["k"], {c: round(v, 4) for c, v in r["phi_star"].items()}, "reversal:", r["reversal"])


if __name__ == "__main__":
    main()
