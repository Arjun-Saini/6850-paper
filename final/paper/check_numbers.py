"""Check the numbers quoted in Track A's paper sections (abstract and Sections 1-8) against the
committed results files. Reads results only; reruns no experiment. The quoted values are listed below by hand;
each decimal value must also appear, as printed, somewhere in those section files, so an edit to the text that
is not mirrored here fails. Integer counts are checked against the results but not searched for in the text. One value (Section 5's 0.3645, a largest fixed
point the results files do not store) is recomputed from exploratory/code/model.py in well under a second.

Usage (repo root):  python3 final/paper/check_numbers.py      exit status 1 if any check fails
"""
import json
import math
import os
import statistics
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "exploratory", "code"))
from model import largest_fixed_point  # noqa: E402


def load(*parts):
    with open(os.path.join(ROOT, *parts)) as fh:
        return json.load(fh)


TA, TB = ("final", "track_a", "results"), ("final", "track_b", "results")
base = load(*TB, "b2_base_case.json")
base_a = load(*TA, "theorem_b_base_case.json")
b2 = load(*TB, "b2_settings.json")
b1 = load(*TB, "b1_grid.json")
r3 = load(*TB, "r3_unequal_clusters.json")
la = load(*TA, "lemma_a_n4k2.json")
lg = load(*TA, "lemma_a_general.json")
ln = load(*TA, "large_n.json")
dv = load(*TB, "diversification.json")

failures = []
SECTIONS = os.path.join(ROOT, "final", "paper", "sections")
TEXT = "\n".join(open(os.path.join(SECTIONS, f)).read() for f in
                 ("abstract.tex", "sec1_intro.tex", "sec2_related.tex", "sec3_model.tex", "sec4_lemma_a.tex",
                  "sec5_theorem_b.tex", "sec6_large_n.tex", "sec7_experiments.tex", "sec8_conclusion.tex"))


def check(where, quoted, value, digits=None, tol=None, in_text=True):
    """quoted: the number as printed in the paper; value: from a results file. Compares at the printed precision.
    With digits set (and in_text), the quoted value, printed to that many digits, must appear in the sections."""
    if digits is not None and in_text and f"{quoted:.{digits}f}" not in TEXT:
        print(f"FAIL {where}: {quoted:.{digits}f} not found in the section text")
        failures.append(where + " (not in text)")
    if digits is not None:
        ok = round(value, digits) == round(quoted, digits)
    elif tol is not None:
        ok = abs(value - quoted) <= tol
    else:
        ok = value == quoted
    print(f"{'ok  ' if ok else 'FAIL'} {where}: paper {quoted}, results {value}")
    if not ok:
        failures.append(where)


def p_minus(s):
    return 2 / (4 * s + math.sqrt(2 * s * (5 * s - 3)))


tp = base["tipping_points"]
S = b2["summary"]

# ---- Abstract and Section 1
phi_P, phi_X = tp["2"]["phi_star"], tp["4"]["phi_star"]
check("abstract/S1/S5: pairs tolerate ~12% less", 12, round(100 * (1 - phi_P / phi_X)))
check("abstract/S1/S5: settings", 288, S["settings_k_ge_2"])
check("abstract/S1/S5: active settings", 110, S["active"])
check("abstract/S1/S2/S5/S8: reversing settings", 72, S["reversal"])
check("abstract/S1/S2/S5/S8: explained by Theorem B", 59, S["predicted_and_reversal"])
check("abstract/S1/S5: hypothesis never fails", 0, S["predicted_not_reversal"])
check("S1: phi*_pairs", 0.1705, phi_P, 4)
check("S1/S5: phi* co-located", 0.1946, tp["1"]["phi_star"], 4)
check("S1/S5: phi* spread", 0.1946, tp["4"]["phi_star"], 4)
check("S1/S4: s_0", 0.634, la["s_open"]["float"], 3)

# ---- Section 4
tab = {row["s"]: row for row in la["table"]}
check("S4: window lower edge at s=0.8", 0.448, tab[0.8]["p_lo"], 3)
check("S4: window lower edge at s=0.9", 0.381, tab[0.9]["p_lo"], 3)
phat = {(r["n"], r["k"]): r["p_hat"] for r in lg["c2_closed_form"]}
table1 = {(4, 2): 0.6667, (6, 2): 0.4417, (6, 3): 0.7881, (8, 2): 0.3281, (8, 3): 0.5999, (8, 4): 0.8401,
          (10, 2): 0.2606, (10, 3): 0.4816, (10, 4): 0.6825, (10, 5): 0.8704, (12, 2): 0.2160, (12, 3): 0.4017,
          (12, 4): 0.5726, (12, 5): 0.7346, (12, 6): 0.8909}
for nk, q in table1.items():
    check(f"S4 Table phat{nk}", q, phat[nk], 4)
g3 = next(r for r in lg["general_c"] if (r["n"], r["c"], r["k"]) == (12, 3, 3))
check("S4: n=12,c=3,k=3 edge at s=0.6", 0.4055, g3["colocation_edge_at_s"]["0.6"][0], 4)
check("S4: n=12,c=3,k=3 edge at s=0.95", 0.3514, g3["colocation_edge_at_s"]["0.95"][0], 4)
check("S4: phat_1", 0.3449, g3["edge_limit_s1"], 4)
check("S4: phat_0", 0.5102, g3["edge_limit_s0"], 4)
g42 = next(r for r in lg["general_c"] if (r["n"], r["c"], r["k"]) == (4, 2, 2))
check("S4: share of square, n=4 k=2 (Track A grid)", 15.2, 100 * g42["share_worst_vs_extremes"], 1)
b1_42 = next(r for r in b1["counts"] if (r["n"], r["k"]) == (4, 2))
check("S4 TODO comment (not paper text): Track B grid count", 754, b1_42["interior_worst"])
check("S4 TODO comment (not paper text): Track B grid points", 3500, b1_42["points"])
top = max((r for r in lg["general_c"] if r["k"] >= 2), key=lambda r: r["share_worst_vs_extremes"])
check("S4: max share", 25.5, 100 * top["share_worst_vs_extremes"], 1)
check("S4: max share at (n, c, k)", (12, 2, 7), (top["n"], top["c"], top["k"]))
check("S4: share 0 at k = n", 0.0, max(r["share_worst_vs_extremes"] for r in lg["general_c"] if r["k"] == r["n"]))
k1 = [r for r in b1["counts"] if r["k"] == 1]
check("S4: share 0 at k = 1 (Track B grid; Track A's general_c has no k = 1 rows)", (True, 0),
      (len(k1) > 0, sum(r["interior_worst"] for r in k1)))

# ---- Section 5
p2 = tp["2"]
check("S5: s_P", 0.8295, p2["s_tip"], 4)
check("S5: r_P", 0.6778, p2["r_tip"], 4)
check("S5: p_P", 0.6100, p2["p_tip"], 4)
check("S5: window lower edge at s_P", 0.4258, p_minus(p2["s_tip"]), 4)
F = base["F_at_pairs_tip"]
check("S5: co-location margin", 0.0124, F["1"] - F["2"], 4)
check("S5: spread margin", 0.0186, F["4"] - F["2"], 4)
check("S5 Table: F_co-located(r_P)", 0.6902, F["1"], 4)
check("S5 Table: F_spread(r_P)", 0.6964, F["4"], 4)
check("S5: closed form phi* spread", 0.1946, base["closed_form_phi_star"]["spread"], 4)
names = {"1": "co-located", "2": "pairs", "4": "spread"}
check("S5: Track A base-case file agrees with Track B's", True,
      all(abs(base_a["phi_star"][names[c]] - tp[c]["phi_star"]) < 1e-12 for c in tp)
      and abs(base_a["pairs_tangency"]["r_P"] - p2["r_tip"]) < 1e-12)
check("S5: grid n", [2, 4, 6, 8], b2["grid"]["n"])
check("S5: grid m", [1, 2, 3], b2["grid"]["m"])
check("S5: grid x", [0.6, 0.7, 0.8, 0.9, 0.95, 1.0], b2["grid"]["x"])
check("S5: reversal tolerance", 1e-4, b2["tolerances"]["reversal"])
check("S5: bisection tolerance", 1e-9, b2["tolerances"]["phi"])
check("S5 Table: reversal pairs", 121, S["pairs_reversal"])
check("S5 Table: hypothesis pairs", 85, S["pairs_hypothesis"])
check("S5 Table: hypothesis without reversal", 0, len(S["pairs_hypothesis_without_reversal"]))
check("S5 Table: reversal settings without hypothesis", 13, S["reversal_not_predicted"])
miss = S["pairs_reversal_without_hypothesis"]
check("S5 Table: reversal pairs without hypothesis", 36, len(miss))
miss_settings = {(r["n"], r["k"], r["m"], r["x"]) for r in miss}
check("S5: settings holding a missed pair", 23, len(miss_settings))
margins = [r["cov_margin"] for r in miss]
check("S5: smallest |margin|", -0.00001, max(margins), 5)
check("S5: largest |margin|", -0.12, min(margins), 2)
check("S5: median margin", -0.019, statistics.median(margins), 3)
check("S5: missed pairs within 0.01", 12, sum(abs(v) <= 0.01 for v in margins))
check("S5: missed pairs with m = 1", 32, sum(r["m"] == 1 for r in miss))
check("S5: missed pairs where co-location is better", 32, sum(r["c"] == 1 for r in miss))
ex = next(s for s in b2["settings"] if (s["n"], s["k"], s["m"], s["x"]) == (8, 2, 1, 0.9))
ex_pair = next(pr for pr in ex["pairs"] if (pr["c"], pr["c2"]) == (1, 4))   # co-located vs four clusters of two
check("S5 example: phi* of c = 4", 0.5422, ex["phi_star"]["4"], 4)
check("S5 example: r at the c = 4 tip", 0.5259, ex["r_tip"]["4"], 4)
check("S5 example: F_co-located(r)", 0.4356, ex["r_tip"]["4"] + ex_pair["cov_margin"], 4)
check("S5 example: co-location fixed point (recomputed from model.py)", 0.3645,
      largest_fixed_point(0.9, 1, 8, 2, 1, ex["phi_star"]["4"]), 4)
bnd = next(r for r in miss if (r["n"], r["k"], r["m"], r["x"]) == (4, 2, 1, 1.0))
check("S5: boundary case s = 3/4", 0.75, bnd["s2"], 6, in_text=False)
check("S5: boundary case p = 2/3", 2 / 3, bnd["p2"], 4, in_text=False)
check("S5: R3 one supplier moved, settings", 110, r3["summary"]["one_moved_below_together"])
check("S5: R3 active settings", 110, r3["summary"]["active"])

# ---- Section 6
lim = {(r["alpha"], r["m"]): r["phi_star"] for r in ln["limit"]}
table3 = {(0.2, 1): [0.778, 0.745, 0.693, 0.646, 0.658, 0.649, 0.655, 0.778],
          (0.4, 1): [0.556, 0.333, 0.387, 0.333, 0.365, 0.363, 0.391, 0.556],
          (0.6, 1): [0.333, 0.184, 0.126, 0.151, 0.151, 0.148, 0.175, 0.333],
          (0.2, 2): [0.529, 0.577, 0.568, 0.514, 0.549, 0.582, 0.607, 0.778],
          (0.4, 2): [0.333, 0.239, 0.274, 0.261, 0.281, 0.313, 0.354, 0.556]}
for key, row in table3.items():
    for c, q in zip(["1", "2", "3", "4", "5", "10", "20", "spread"], row):
        check(f"S6 Table limit alpha={key[0]} m={key[1]} c={c}", q, lim[key][c], 3)
check("S6: x for limit table", 0.9, ln["limit"][0]["x"])
fin = {r["n"]: r["phi_star"] for r in ln["convergence"]["finite_n"]}
check("S6: finite n computed", [10, 20, 40, 80, 160], sorted(fin))
for n, row in {10: [0.329, 0.242, 0.292], 40: [0.398, 0.226, 0.282], 160: [0.461, 0.266, 0.304]}.items():
    for c, q in zip(["1", "2", "5"], row):
        check(f"S6 Table finite n={n} c={c}", q, fin[n][c], 3)
for c, q in zip(["1", "2", "5"], [0.556, 0.333, 0.365]):
    check(f"S6 Table finite limit c={c}", q, ln["convergence"]["limit"][c], 3)
check("S6: gap at n=10", 0.087, fin[10]["1"] - fin[10]["2"], 3)
check("S6: gap at n=160", 0.195, fin[160]["1"] - fin[160]["2"], 3)
check("S6: ordering limit predicts at every finite n", True,
      all(f["2"] < f["5"] < f["1"] == f["spread"] for f in fin.values()))

# ---- Section 8
amt = {(r["sweep"], r["level"]): r for r in dv["amount"] if r["m"] == 1}
check("S8: setting", dict(n=12, k=4, m=1, x=0.9), dv["main"])
check("S8: working share, one region", 68.6, 100 * amt[("moved", 0)]["share"], 1)
check("S8: working share, 3 moved", 68.4, 100 * amt[("moved", 3)]["share"], 1)
check("S8: collapse point, one region", 0.427, amt[("moved", 0)]["phi_star"], 3)
check("S8: collapse point, 3 moved", 0.362, amt[("moved", 3)]["phi_star"], 3)
check("S8: even split working share", 79.5, 100 * amt[("moved", 6)]["share"], 1)
check("S8: even split collapse point", 0.348, amt[("moved", 6)]["phi_star"], 3)
main_sum = next(s for s in dv["summary"] if s["name"] == "n=12, x=0.9")
check("S8: settings", 29, main_sum["settings"])
part = main_sum["partial"]["0.5"]
check("S8: partial splits", 116, sum(part.values()))
check("S8: trade-offs", 32, part["tradeoff"])
check("S8: worse on both", 11, part["hurts"])
check("S8: full spreading never worse (all maps, independent shocks)", 0,
      sum(s["fully_spread"]["0.5"]["tradeoff"] + s["fully_spread"]["0.5"]["hurts"]
          for s in dv["summary"] if "delta" not in s["name"]))

# ---- Sections 3 and 7 (backup version: drafted from Track B's code and results)
def tb(name):
    return load(*TB, name)


check("S3: base case extremes", 0.1946, tp["1"]["phi_star"], 4)
check("S7: grid settings / active / reversals", (288, 110, 72), (S["settings_k_ge_2"], S["active"], S["reversal"]))
fc = {(r["m"], r["k"]): r for r in tb("fig_phi_vs_c.json")["rows"]}
check("S7 Fig 2: m=1, k>=2 every intermediate c below both extremes", True,
      all(fc[(1, k)]["interior_worst"] == [2, 3, 4, 6] for k in (2, 3, 4)))
check("S7 Fig 2: k=4 m=1 extremes", 0.427, fc[(1, 4)]["phi_star"]["1"], 3)
check("S7 Fig 2: k=4 m=1 c=2", 0.348, fc[(1, 4)]["phi_star"]["2"], 3)
check("S7 Fig 2: k=1 m=1 flat", 0.907, max(fc[(1, 1)]["phi_star"].values()), 3)
check("S7 Fig 2: k=1 m=1 flat (min)", 0.907, min(fc[(1, 1)]["phi_star"].values()), 3, in_text=False)
check("S7 Fig 2: m=2, k=1 rises in c", True,
      all(a < b for a, b in zip(*[[fc[(2, 1)]["phi_star"][c] for c in cs] for cs in (["1", "2", "3", "4", "6"], ["2", "3", "4", "6", "12"])])))
check("S7 Fig 2: m=2, co-location weakest for k<=3", True,
      all(min(fc[(2, k)]["phi_star"], key=fc[(2, k)]["phi_star"].get) == "1" for k in (1, 2, 3)))
check("S7 Fig 2: m=2 k=4 c=2", 0.193, fc[(2, 4)]["phi_star"]["2"], 3)
check("S7 Fig 2: m=2 k=4 c=1", 0.196, fc[(2, 4)]["phi_star"]["1"], 3)
r1, r2, r6 = tb("r1_capacity.json"), tb("r2_partial_damage.json"), tb("r6_correlated_shocks.json")
g = lambda d: {x["level"]: x for x in d["grid_summary"]}
check("S7 R1 grid reversals", [72, 71, 56, 43, 20], [g(r1)[v]["reversal"] for v in (0.0, 0.1, 0.25, 0.5, 1.0)])
check("S7 R1 grid active", [110, 110, 94, 75, 39], [g(r1)[v]["active"] for v in (0.0, 0.1, 0.25, 0.5, 1.0)])
c1 = [c for c in r1["curves"] if c["m"] == 1]
check("S7 R1 base case: pairs worst at every CV < 1, all 0 at CV 1", True,
      all(c["interior_worst"] == [2] for c in c1 if c["level"] < 1) and
      all(v == 0 for c in c1 if c["level"] == 1.0 for v in c["phi_star"].values()))
check("S7 R2 grid reversals", [72, 66, 57, 40, 18], [g(r2)[v]["reversal"] for v in (1.0, 0.95, 0.9, 0.8, 0.6)])
c2 = {c["level"]: c for c in r2["curves"] if c["m"] == 1}
check("S7 R2 base case: pairs worst at 0.85, not at 0.8", (True, False),
      (c2[0.85]["interior_worst"] == [2], c2[0.8]["interior_worst"] == [2]))
r3s = r3["summary"]
check("S7 R3 settings / active / one moved / worst unequal", (270, 110, 110, 72),
      (r3s["settings"], r3s["active"], r3s["one_moved_below_together"], r3s["worst_is_unequal"]))
check("S7 R3 3+1", 0.162, r3["base_case"][0]["phi_star"]["3+1"], 3)
check("S7 R3 2+2", 0.171, r3["base_case"][0]["phi_star"]["2+2"], 3)
r4 = {s["m"]: s for s in tb("r4_mixed_geographies.json")["summary"]}
check("S7 R4 worst mix m=1 all pairs, m=2 all co-located", (1.0, 1.0), (r4[1]["worst_mix"]["w2"], r4[2]["worst_mix"]["w1"]))
check("S7 R4 mixes below both extremes / grid size", (229, 231),
      (r4[1]["mixes_below_both_extremes"], sum(x["m"] == 1 for x in tb("r4_mixed_geographies.json")["grid"])))
r4g = [x for x in tb("r4_mixed_geographies.json")["grid"] if x["m"] == 1]
r4base = min(r4[1]["pure"]["1"], r4[1]["pure"]["4"])
check("S7 R4 mixes with pairs: all below both", (210, 210),
      (sum(x["w2"] > 0 for x in r4g), sum(x["w2"] > 0 and x["phi_star"] < r4base for x in r4g)))
check("S7 R4 mixes without pairs below both", (19, 21),
      (sum(x["w2"] == 0 and x["phi_star"] < r4base for x in r4g), sum(x["w2"] == 0 for x in r4g)))
check("S7 R4 lowest no-pairs mix", 0.189, min(x["phi_star"] for x in r4g if x["w2"] == 0), 3)
r5 = tb("r5_cycles.json")
r5m1 = [s for s in r5["summary"] if s["m"] == 1]
check("S7 R5 networks per point", 40, r5["params"]["nets"])
check("S7 R5 pairs low", 0.171, min(s["geos"]["2"]["phi_star_sim"] for s in r5m1), 3)
check("S7 R5 pairs high", 0.174, max(s["geos"]["2"]["phi_star_sim"] for s in r5m1), 3)
check("S7 R5 others low", 0.195, min(s["geos"][c]["phi_star_sim"] for s in r5m1 for c in ("1", "4")), 3)
check("S7 R5 others high", 0.198, max(s["geos"][c]["phi_star_sim"] for s in r5m1 for c in ("1", "4")), 3)
check("S7 R5 within 0.004 of tree", True,
      max(abs(gg["phi_star_sim"] - gg["phi_star_tree"]) for s in r5m1 for gg in s["geos"].values()) < 0.004)
c6 = {c["level"]: c["phi_star"] for c in r6["curves"] if c["m"] == 1}
check("S7 R6 co-location unaffected", 0.1946, max(v["1"] for v in c6.values()), 4)
check("S7 R6 spread worst exactly from rho=0.3 on", True,
      all((min(v, key=v.get) == "4") == (lvl >= 0.3) for lvl, v in c6.items()))
check("S7 R6 grid interior worst at rho=1 / reversals", (43, 98), (g(r6)[1.0]["interior_worst"], g(r6)[1.0]["reversal"]))

print(f"\n{len(failures)} failure(s)" + (": " + "; ".join(failures) if failures else ""))
sys.exit(1 if failures else 0)
