"""Figures for the diversification experiments, drawn from results/diversification.json:

  fig_tradeoff.pdf   firms still working against shock size, by layout (solved lines, simulated dots)
  fig_when.pdf       where two regions, and full spreading, beat keeping everyone together
  fig_amount.pdf     moving suppliers to a second region one at a time

Usage:  python3 final/track_b/code/fig_diversification.py
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

from b3_key_figure import AQUA, BLUE, INK, MUTED, ORANGE  # noqa: E402  (also applies the shared rcParams)
from robust_core import FIGURES, RESULTS  # noqa: E402

LAYOUT = {1: ("one region", AQUA), 2: ("two regions", ORANGE), 12: ("fully spread", BLUE)}


def save(fig, name):
    fig.savefig(os.path.join(FIGURES, name), metadata={"CreationDate": None})
    plt.close(fig)


def tradeoff(res):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
    for ax, cv, title in zip(axes, res["curves"], ("hit region loses all its suppliers",
                                                   "hit region loses 80% of its suppliers")):
        for t in cv["theory"]:
            if t["c"] not in LAYOUT:
                continue
            name, color = LAYOUT[t["c"]]
            phi, share = np.array(t["phi"]), np.array(t["share"])
            ax.plot(phi, share, color=color, label=name, solid_joinstyle="round")
            sim = [s for s in cv["sim"] if s["c"] == t["c"]]
            ax.plot([s["phi"] for s in sim], [s["median"] for s in sim], "o", ms=4, color=color,
                    mec="white", mew=0.8, zorder=3)
        ax.set_title(title, fontsize=8)
        ax.set_xlabel("shock size (chance a region is hit)")
        ax.set_ylim(0, 1.02)
        ax.set_xlim(0, 0.5 if cv["delta"] == 1.0 else 0.6)
    axes[0].set_ylabel("share of firms working")
    axes[0].legend(loc="lower left")
    fig.tight_layout()
    save(fig, "fig_tradeoff.pdf")


KINDS = {"helps": ("better or same on both", BLUE, "+"), "tradeoff": ("more firms working, but collapses sooner", ORANGE, "±"),
         "hurts": ("worse on both", INK, "−")}


def when(res):
    rows = res["map"]["n=12, x=0.9"]
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.35), sharey=True)
    for ax, c, title in zip(axes, (2, 12), ("two regions", "fully spread (12 regions)")):
        for r in rows:
            kind = next(l["kind"]["0.5"] for l in r["layouts"] if l["c"] == c)
            _, color, mark = KINDS[kind]
            ax.add_patch(Rectangle((r["k"] - 0.47, r["m"] - 0.47), 0.94, 0.94, color=color, lw=0))
            ax.text(r["k"], r["m"], mark, ha="center", va="center", fontsize=9,
                    color="white" if kind != "tradeoff" else INK)
        ax.set_xlim(0.4, 8.6)
        ax.set_ylim(0.4, 4.6)
        ax.set_xticks(range(1, 9))
        ax.set_yticks(range(1, 5))
        ax.grid(False)
        ax.set_xlabel("suppliers needed, out of 12")
        ax.set_title(title, fontsize=8)
    axes[0].set_ylabel("different inputs per firm")
    fig.legend(handles=[Patch(color=col, label=f"{mk}  {lab}") for lab, col, mk in KINDS.values()],
               loc="lower center", ncol=3)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    save(fig, "fig_when.pdf")


def amount(res):
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.5))
    for ax, key, ylabel in ((axes[0], "share", "share of firms working\nafter a moderate shock"),
                            (axes[1], "phi_star", "shock that collapses\nthe network")):
        ax.axvspan(0.5, res["main"]["k"] - 0.5, color="#f0efe9", lw=0)
        for m, color, ls in ((1, BLUE, "-"), (2, ORANGE, "-")):
            rr = sorted((r for r in res["amount"] if r["m"] == m and r["sweep"] == "moved"), key=lambda r: r["level"])
            ax.plot([r["level"] for r in rr], [r[key] for r in rr], ls, marker="o", ms=4, mec="white", mew=0.8,
                    color=color, label=f"{m} input" + ("s" if m > 1 else ""))
        ax.set_xlabel("suppliers moved to a second region (of 12)")
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, 1.0 if key == "share" else 0.5)
    axes[0].text(2, 0.36, "second region\ntoo small to keep\na firm running", ha="center", va="center",
                 fontsize=7, color=MUTED)
    axes[1].legend(loc="upper right")
    fig.tight_layout()
    save(fig, "fig_amount.pdf")


if __name__ == "__main__":
    with open(os.path.join(RESULTS, "diversification.json")) as fh:
        res = json.load(fh)
    for draw in (tradeoff, when, amount):
        draw(res)
