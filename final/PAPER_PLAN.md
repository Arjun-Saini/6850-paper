# Final paper: status and plan

Written Dec 14, 2026. **Due Tue Dec 15, 2:30pm** (Gradescope). About 10–15 pages, LaTeX, conference style. Must include math and computation. Genre: a theoretical project with simulations.

## 1. Where everything stands (as of `git fetch`, Dec 14)

| Branch | Last commit | What it holds | Merged? |
|---|---|---|---|
| `main` | Nov (PR #1) | Exploratory paper, model, simulator, experiments E1–E6 | — |
| `final-project-roadmap` (Arjun, current) | Dec 4, `9302ea5` | Roadmap, plan.md, slides, **all of Track B**: B1–B3, R1–R6, figures 2–3, the one-supplier-moved result, the diversification experiments | 15 commits ahead of `main` |
| `origin/aryavardhan/track-a` (Kris) | Nov 18, `8361fc4` | **All of Track A theory**: Lemma A (n = 4, k = 2 closed form, and general c = 2), Claim 3′, Theorem B, large-n limit, verified citations + `refs_track_a.bib` | **Not merged.** Forked at `ec6f1ca`; `git merge-tree` shows it merges into `final-project-roadmap` **without conflicts** (28 new files, all under `final/track_a/`) |
| `origin/aryavardhan/presentation-prep` | Nov | Exploratory-talk study guide | Not needed for the paper |
| `aryavardhan/geography-kcore` (local only) | — | Already merged into `main`; remote branch is gone | Can be deleted locally |

**Done:** every theory and computation item in plan.md §5 (Lemma A, Theorem B, large-n, R1–R6), plus one result not in the plan (diversification trade-off, n = 12, k = 4).

**Not done:**
- No `final/paper/` exists. No section of the final paper has been written.
- Track A's `theorem_b.md` never got its "Evidence" section, which needs B2's numbers. B2's README has them (59 of 72 reversals explained, 0 false positives).
- Track A never ran its cross-check against B1's `cov()`. B1's README says the window edges match Track A's closed form to 1e-15, so this is done from Track B's side.
- `notes/one_supplier_moved.md` is marked "not yet checked by Track A".
- The exploratory-paper references were never given the Crossref check (Track A note "W6").

## 2. What the course allows us to reuse

Per Kleinberg's answer: treat the exploratory paper as a prior paper. **Cite it, build on its methods and results, but don't repeat its text.** Reusing the same bibliography entries is fine.

In practice:
- **Cite** the exploratory paper as `[SS26]` (Saini and Singh, CS 6850 exploratory paper, 2026).
- **Model recap** (about ½ page): restate the k-of-n / regional-shock model in **new wording and new notation order**. Write it around the single-firm coverage C_c(s, p) that all new results use. Don't copy the old setup paragraph or the three coverage formulas sentence by sentence.
- **Claims 1–3 and Example 1:** state them in one or two lines each as "[SS26, Claim k]", with **no proofs**. Claim 3′ (any refinement) is new and gets a full statement and proof.
- **EGL / CNST / DGM:** no paper-by-paper summaries. Fold them into Related Work in one or two sentences each, positioned for this question.
- **Exploratory figures and Table 1:** don't reuse. Use the Track B figures instead. One sentence can say the simulator was validated in [SS26] (3,360 runs, mean error 0.0025).
- **Correction to note:** [SS26] says "72 of 109". The recount (B2) gives **72 of 110** active settings. Say so in a footnote.

## 3. Style to match (from the exploratory paper)

- **Formal results:** short, precise statements labeled Claim/Lemma/Theorem/Example, each followed by a compact proof ("*Proof.* … □"), usually one paragraph. Give the intuition right after the proof, in plain words ("A paired firm often loses exactly one pair…").
- **Numbers:** every result has a concrete number next to it (φ\* = 0.1705, "in 72 of …"). Use 3–4 significant digits and give the exact parameter setting each time.
- **Wording:** plain, declarative sentences, mostly short. Use "we". Don't oversell; state scope honestly.
- **Course ties:** link to the course text where it is natural (Easley–Kleinberg §19.2 thresholds, §21.8 branching processes, complex contagion, k-cores).
- **Figure captions:** captions explain each panel ("(a) … (b) …"). Every simulation figure carries its sample size and CI method.
- **End matter:** an "AI use acknowledgment" paragraph in the same form as before.

## 4. Format

**Recommendation:** `acmart` with `sigconf,nonacm`. This is the ACM two-column conference format that EC, the natural venue for this work, uses, and it is installed in TeX Live 2024. Target about **10–11 pages**, plus references and a short appendix for long proofs. Two-column pages are dense, so this is roughly 15+ single-column pages and meets the 10–15 page target.

Alternative if two-column is too dense to fill well by tomorrow: `acmart` `acmsmall,nonacm` (single column), target 13–15 pages.

Layout:
```
final/paper/
  main.tex                 preamble, title, abstract, \input sections, bibliography
  sections/{intro,related,model,single_firm,network,large_n,experiments,discussion}.tex
  refs.bib                 merged: exploratory refs + refs_track_a.bib + [SS26]
  figures/                 copied from final/track_b/figures (+ any new ones)
```
Build with `latexmk -pdf main.tex`.

## 5. Narrative

**Title (draft):** *When Does Spreading Suppliers Across Regions Backfire? Regional Shocks and k-of-n Sourcing in Supply Networks*

**One-sentence thesis:** When firms need more than one working supplier (k ≥ 2), a partial geographic split can be less shock-tolerant than either extreme. This is a single-firm convexity effect. The network's cascade pushes supplier reliability into the window where it bites, right at the tipping point. The effect survives capacities, cycles and firm heterogeneity, and fades under partial regional damage.

The lead finding is the **mechanism and its conditions**, not "pairs are worst" (plan.md guardrail). The plan.md guardrails still apply:
- Don't headline the m = 1 tie.
- Say the effect matters near the tipping point, and that the base-case gap is about 12%.
- Every number comes from `results/*.json`.

## 6. Section-by-section content and sources

| § | Section | Pages (2-col) | Content | Source |
|---|---|---|---|---|
| — | Abstract | ¼ | Question, mechanism, three headline numbers | — |
| 1 | Introduction | 1 | China+1 / dual-region motivation (not overclaimed). k-of-n plus regional shocks. Contributions list (Lemma A, Claim 3′, Theorem B, large-n, experiments). Relation to [SS26] stated explicitly | new |
| 2 | Related work | 1 | EGL, DGM, CNST briefly, positioned. Supply chain: Ang–Iancu–Swinney, Bimpikis–Fearing–Tahbaz-Salehi (closest mechanism), Papachristou et al. (k = 1, recommends diversification). Diversification-backfires in finance: AOT 2015, Battiston et al. 2012, Wagner 2010 (worded per `citations.md`). Reliability: Kuo–Zuo 2003, Bai–Yun–Chung 1991 (common-cause failure = our c = 1) | `track_a/notes/citations.md` (positioning paragraph drafted there) |
| 3 | Model and prior results | 1 | Recap in new words. Define C_c(s, p) and partitions (b₁, …, b_c). F(r) = C(s, xr)^m. r\*, ρ, φ\*. Cite [SS26] Claims 1–3 without proofs. **Claim 3′** (k = 1: any refinement helps) with its one-line identity proof φs(1−u)(1−v) ≥ 0, and the counterexample that non-nested "more regions" can hurt (21 of 43 pairs) | `track_a/notes/claim3_refinement.md` |
| 4 | The single-firm window (Lemma A) | 1.5–2 | (a) n = 4, k = 2 closed form: C₂ − C₁ = s(1−s)p²(2−p)(3p−2), so the upper edge is 2/3. C₂ − C₄ = s(1−s)p² g(s, p), so p₋(s) = 2/(4s + √(2s(5s−3))). The window opens at s₀ = (3−√3)/2. (b) **Lemma R** (monotone ratio) gives the general c = 2 cutoff p̂(n, k) for all (n, k), with the p̂ table. (c) General c: s → 0 and s → 1 limits; the rest is numerical, stated honestly. (d) **Proposition (one supplier moved):** splitting n into (n−1, 1) is worse than co-location for every k ≥ 2 and m. (e) Interpretation: the knife-edge "exactly k left" state, the S-shape counterpart of Claim 3's convexity. **Figure 1:** window in the (s, p) plane | `track_a/notes/lemma_a_n4k2.md`, `lemma_a_general.md`, `track_b/notes/one_supplier_moved.md`; `fig_key_window.pdf` |
| 5 | From firm to network (Theorem B) | 1.5 | Lemma 1 (IVT comparison), Lemma 2 (the tangency point is attained), Theorem B, and the corollary for n = 4, k = 2. Base case at the exact tangency: φ\*_P = 0.170541, r_P = 0.677802, p_P = 0.610022, F_spread = 0.696428, F_coloc = 0.690236 (use **B2's exact values**, not Track A's 1e-6-tolerance values). **Evidence on the grid:** 110 active settings, 72 reversals; the hypothesis holds in 59 of them, with **0 false positives**; 13 settings / 36 pairs are reversals the hypothesis misses, with the n = 8 example. Explain why: the comparison is at a single point. The x = 1 boundary example sits exactly on the window edge. Key figure overlays the network's (s, x·r\*) path on the window | `track_a/notes/theorem_b.md`, `track_b/README.md` (B2), `results/b2_*.json`, `b3_paths.json` |
| 6 | Many suppliers (large-n limit) | 1 | Coverage → Pr[Bin(c, s) ≥ ⌈cα/p⌉]. Tipping-point condition g_c(s) ≥ α/x. **Markov argument:** every intermediate c is below spread, and for m = 1 below co-location too. Closed form for c = 2. Limit table and finite-n table (n = 10…160; the gap widens 0.086 → 0.195). Say the swap of limits is not proved | `track_a/notes/large_n.md`, `results/large_n.json` |
| 7 | Experiments | 2.5–3 | 7.1 **Diversification trade-off** (main computational result; n = 12, k = 4): partial moves below k give no benefit and an earlier collapse (68.6% → 68.4%, φ\* 0.427 → 0.362). Two regions help up to φ ≈ 0.34 but collapse at 0.348 vs 0.427. The 116-comparison map: 73 / 32 / 11. Full spreading is never worse (104 settings). Simulation matches within 0.004. 7.2 **φ\* vs c** for n = 12, k = 1–4 (fig 2). 7.3 **Robustness R1–R6** (table + fig 3): R1 survives, R2 fades (base case flips at δ ≈ 0.8–0.85), R3 stronger (3+1 = 0.1617), R4 survives (229/231), R5 cycles survive (0.171–0.174 vs 0.195–0.198), R6 changes (spread becomes worst above ρ ≈ 0.2) | `track_b/README.md`, `results/diversification.json`, `r1–r6*.json`; `fig_tradeoff/when/amount`, `fig_phi_vs_c`, `fig_robustness_m{1,2}` |
| 8 | Discussion and limitations | ¾ | When it applies: near the cliff, which EGL's equilibrium bunching makes plausible. Managerial reading: a second region only helps if it can carry the firm alone. Limits: independent regions (R6), mean-field trees, φ\* not observable. Future work, one sentence each: endogenous choice of c, data test with per-input exposure | new |
| — | References, AI acknowledgment, Appendix | 1–1.5 | Longer proofs (Lemma R, Lemma 2, large-n tipping condition) if the body runs long | — |

**Figures (5–6):**
1. `fig_key_window`
2. `fig_tradeoff` + `fig_when` (side by side)
3. `fig_amount`
4. `fig_phi_vs_c`
5. `fig_robustness_m1` (m2 in the appendix)

**Tables (2–3):**
- p̂(n, k)
- B2 evidence
- Robustness summary

## 7. Tasks, in order (one day)

| # | Task | Est. | Notes |
|---|---|---|---|
| T0 | **Confirm with Kris**: (a) OK to merge `origin/aryavardhan/track-a` into `final-project-roadmap` (clean merge) or just read his notes via `git show`; (b) author name on the paper (slides say "Kris Singh", exploratory paper says "Aryavardhan Singh"); (c) who writes which sections | 15 min | Track A's handoff says not to merge without Kris's yes |
| T1 | Merge Track A. Run `pytest exploratory/tests final/track_a/tests final/track_b/tests` | 15 min | Tests only, no reruns of experiments |
| T2 | Scaffold `final/paper/`: acmart preamble, theorem envs, macros (`\phistar`, `\Cov`), section files, merged `refs.bib` with an `[SS26]` entry, figures copied | 30 min | |
| T3 | Write §3–§6 (theory) from the Track A notes, converting Markdown proofs to LaTeX | 3–4 h | Biggest block. Can be split with Kris |
| T4 | Write §7 from the Track B README + JSON. Build the robustness table | 2 h | Pull each number from JSON, not the README |
| T5 | Write §1, §2, §8, abstract | 1.5 h | §2 from `citations.md`'s positioning paragraph |
| T6 | Figure pass: check that labels and fonts read at two-column width. Regenerate only if unreadable (scripts are in `track_b/code/`) | 30 min | |
| T7 | Number check: every number in the .tex traced to a `results/*.json` key | 45 min | plan.md guardrail |
| T8 | Final read for overlap with the exploratory text (no reused sentences), length, compile, submit PDF to Gradescope | 45 min | Before 2:30pm Dec 15 |

## 8. Open questions for you

1. **Format:** two-column `sigconf` (recommended) or single-column `acmsmall`?
2. **Merging Track A:** merge Kris's branch now, or treat his notes as read-only sources?
3. **Author name:** "Aryavardhan Singh" or "Kris Singh"?
4. **Slide 2's bar chart** ("how much smaller a shock partial splits survive", 0/3/16/35/49% by k, n = 8) and the claim "when firms need more than half their suppliers, a partial split was the worst option every time": I couldn't find the script that produced them in the repo. Include them only if we can point to the script or rerun it. The k > n − b case of Lemma A (losing any one cluster is fatal) proves a version of the claim and may be the better thing to cite.
