"""Draw the paper's Figures 1-3 into final/paper/figures/ from Track B's committed results, with Track B's own
plotting code. Reruns no experiment and writes no results file.

  Figure 1  fig_key_window.pdf  b3_key_figure.build(), network paths read from results/b3_paths.json
  Figure 2  fig_phi_vs_c.pdf    fig_phi_vs_c.draw(), rows read from results/fig_phi_vs_c.json
  Figure 3  fig_robustness.pdf  fig_robustness.draw(m=1), panels read from results/r1..r6 *.json

Figure 1's shading is the closed-form single-firm coverage on a grid (cheap, no network solve); its paths come
from the results file rather than from re-solving the network.

Usage (repo root):  python3 final/paper/make_figures.py        (needs matplotlib; see final/track_a/requirements.txt)
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
TB = os.path.join(ROOT, "final", "track_b")
sys.path[:0] = [os.path.join(TB, "code"), os.path.join(ROOT, "exploratory", "code")]

import b3_key_figure  # noqa: E402
import fig_phi_vs_c  # noqa: E402
import fig_robustness  # noqa: E402

RESULTS = os.path.join(TB, "results")
OUT = os.path.join(HERE, "figures")


def figure1():
    with open(os.path.join(RESULTS, "b3_paths.json")) as fh:
        saved = json.load(fh)
    by_c = {p["c"]: p for p in saved["paths"]}
    assert saved["setting"] == b3_key_figure.BASE, saved["setting"]
    # Use the saved paths instead of re-solving the network; build() otherwise draws exactly as Track B does.
    b3_key_figure.network_path = lambda c, *a, **kw: by_c[c]
    with tempfile.TemporaryDirectory() as tmp:          # build() also writes a paths file: keep it out of results/
        tips = b3_key_figure.build(fig_path=os.path.join(OUT, "fig_key_window.pdf"),
                                   res_path=os.path.join(tmp, "b3_paths.json"))
    assert len(tips) == len(saved["tipping_points"]), (len(tips), len(saved["tipping_points"]))
    for t, s in zip(tips, saved["tipping_points"]):   # in_window is recomputed from coverage; must match the file
        assert t["c"] == s["c"] and t["in_window"] == s["in_window"], (t, s)
    return tips


def figure2():
    with open(os.path.join(RESULTS, "fig_phi_vs_c.json")) as fh:
        rows = json.load(fh)["rows"]
    fig_phi_vs_c.draw(rows, os.path.join(OUT, "fig_phi_vs_c.pdf"))


def figure3():
    """Track B's panel, with two display fixes applied just before saving (no data changes): in R1 spread and
    co-location coincide, so spread is redrawn dashed on top; R4's title is raised clear of the 'pairs' label."""
    real_subplots = fig_robustness.plt.subplots

    def subplots(*args, **kwargs):
        fig, axes = real_subplots(*args, **kwargs)
        real_savefig = fig.savefig

        def savefig(*a, **kw):
            flat = axes.ravel()
            spread = b3_key_figure.COLORS[4]
            for line in flat[0].get_lines():                       # R1
                if line.get_color() == spread:
                    line.set_linestyle("--")
                    line.set_zorder(5)
            flat[3].set_title(flat[3].get_title(), fontsize=8, pad=14)   # R4
            return real_savefig(*a, **kw)

        fig.savefig = savefig
        return fig, axes

    fig_robustness.plt.subplots = subplots
    try:
        fig_robustness.draw(RESULTS, 1, os.path.join(OUT, "fig_robustness.pdf"))
    finally:
        fig_robustness.plt.subplots = real_subplots


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for t in figure1():
        print(f"Figure 1: {t['label']}: phi* = {t['phi_star']:.4f}, tip in window = {t['in_window']}")
    figure2()
    figure3()
    print("wrote", ", ".join(sorted(os.listdir(OUT))), "to", OUT)
