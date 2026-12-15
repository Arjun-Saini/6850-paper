# Final paper: Track A pieces (Dec 15, 2026)

Track A's (Kris's) parts of the final paper, as LaTeX that matches `exploratory/paper.tex` (natbib numbers, amsthm, booktabs), and `main.tex`, which assembles them with placeholders for Arjun's Sections 3 and 7.

| File | What | Status |
|---|---|---|
| `main.tex` | Main file: exploratory preamble + theorem environments, all sections in order, merged bibliography (17 entries) | Builds with §3/§7 placeholders; Arjun owns the title |
| `sections/sec3_model.tex`, `sections/sec7_experiments.tex` | **Placeholders** for Arjun: a TODO plus the labels the other sections use; §7 holds the Figure 2 and 3 floats (Figure 1 is in §4) | Replace the TODO text; keep the figure floats |
| `sections/ai_use_note.tex` | Draft AI-use note, commented out in `main.tex` | **Draft** for both authors to check |
| `figures/` | Figures 1–3 (`fig_key_window`, `fig_phi_vs_c`, `fig_robustness` = Track B's m = 1 panel) | From `make_figures.py` |
| `make_figures.py` | Draws Figures 1–3 with Track B's plotting code from Track B's committed results (reruns nothing, writes no results) | `python3 final/paper/make_figures.py` |
| `check_numbers.py` | Checks every number in the abstract and §1, 2, 4, 5, 6, 8 against the results files | `python3 final/paper/check_numbers.py` |
| `sections/abstract.tex` | Abstract | **Draft** by Track A for Arjun to adjust |
| `sections/sec1_intro.tex` | §1 Introduction | **Draft**; check the §7 summary bullet against your results |
| `sections/sec2_related.tex` | §2 Related work | Final from Track A |
| `sections/sec4_lemma_a.tex` | §4 Lemma A | Final from Track A |
| `sections/sec5_theorem_b.tex` | §5 Theorem B (incl. Corollary 2, one supplier moved) | Final from Track A |
| `sections/sec6_large_n.tex` | §6 Large-n limit | Final from Track A |
| `sections/sec8_conclusion.tex` | §8 Conclusion, limits, diversification as future work | **Draft** |
| `bibitems_track_a.tex` | 6 new `\bibitem` lines for §2 | Paste into `thebibliography` |
| `refs_track_a.bib` | BibTeX for all 12 sources cited in §2 | If you switch to BibTeX |
| `track_a_preview.tex` | Earlier preview build, superseded by `main.tex` | Kept for reference |

## Using the sections
Add to the preamble, after `\newtheorem{claim}{Claim}`:
```
\newtheorem{lemma}{Lemma}
\newtheorem{theorem}{Theorem}
\newtheorem{proposition}{Proposition}
\newtheorem{corollary}{Corollary}
\newtheorem*{lemmaA}{Lemma A}
\newtheorem*{lemmaR}{Lemma R}
\newtheorem*{theoremB}{Theorem B}
```
Then `\input{sections/...}` in order. Labels the sections expect from §3 and §7 (rename if yours differ): `thm:abrupt` (Claim 1), `thm:closed` (Claim 2), `thm:mono` (Claim 3), `sec:model`, `sec:experiments`. `fig:keywindow` (Track B's key figure, now `final/paper/figures/fig_key_window.pdf`) is defined in §4 next to its first citation. Labels they define: `sec:intro`, `sec:related`, `sec:lemmaA`, `sec:theoremB`, `sec:largen`, `sec:conclusion`.

## Page budget (limit: 10–15 pages, treated as strict)
`main.tex` (Dec 15, built with Tectonic 0.17.0; pdflatex should match closely) is 9 pages, the last about one-fifth full, so about 8.2 pages are used: title, abstract, §1, §2, §4–6, §8, all three figures and the 17 references, with §3 and §7 as one-line placeholders. That leaves **about 6.8 pages for the text of §3 and §7** (their figures are already counted). Dropping the five uncited references gives back about 0.3 pages. Rebuild and check the count after adding your sections: float placement shifts.

## Numbers
Every number comes from a results file: base case from `final/track_b/results/b2_base_case.json` (= `final/track_a/results/theorem_b_base_case.json`); grid from `final/track_b/results/b2_settings.json`; R3 from `r3_unequal_clusters.json`; Lemma A from `final/track_a/results/lemma_a_*.json`; large n from `final/track_a/results/large_n.json`; diversification from `final/track_b/results/diversification.json`. One choice to make: §4 quotes the share of the (s, p) square where pairs are worst on Track A's grid (15.2%); plan.md's grid gives 754 of 3,500 (Track B `b1_grid.json`, a narrower p-range). §4 keeps 15.2% with a `% TODO` for Arjun; quote only one. `check_numbers.py` checks every quoted number and exits nonzero on a mismatch. Requirements, including matplotlib for the figures: `final/track_a/requirements.txt`.

## Open after review (Dec 15)
For the authors to decide; none is changed in the text:
- **L > 0 as a hypothesis.** §5 and §8 call an abrupt collapse (L > 0 at the tipping point) a hypothesis checked numerically. But for km ≥ 2, F(r) ≤ C r² on [0, 1], so every positive fixed point is at least 1/C and L ≥ 1/C > 0. Corollary 2's proof already uses F = O(r²), and Claim 1 (§3) may prove it. If Claim 1 covers it, drop the hypothesis and the Limits sentence; otherwise state the bound as a lemma.
- **Claim 2 must state that co-location tolerates no more than spread for every m.** Corollary 2 ("below both extremes") and §6 rely on it. The sec3 placeholder lists this.
- **Claim 3 must be stated for single-firm coverage**, since Proposition 1 uses it that way.
- **§7 must match two grids:** Theorem B's grid as §5 states it (n ∈ {2, 4, 6, 8}, 288 settings, 110 active) and R3's (n ∈ {4, 6, 8}, 270 settings, 110 active), and the §1 robustness bullet.
- **Track B's README** labels the n = 8 missed-pair example "co-located vs spread"; it is c = 4 (four clusters of two).
- **Figure 3, R4 panel:** the "pairs" vertex label overlaps the panel title.
- **Figure 3, R1 panel:** spread and co-location coincide, so the spread line is hidden. Both are Track B plotting code.
- **Reference list:** [6]–[10] are uncited unless §3/§7 cite them. The list is in source order, not citation order (cosmetic).
- **Placeholders:** the title, the running header, and the figure captions.

## Backup final version (branch `aryavardhan/final-backup`, Dec 15)
A complete paper Kris could submit if Arjun's version isn't ready. `final/paper/main.pdf` is the built PDF (10 pages, Tectonic 0.17.0).
- **§3:** adapted from the exploratory paper's model section and generalized to c clusters; the coverage formula matches `final/track_b/code/coverage.py`.
- **§7:** written from Track B's committed results only. Every number in §3 and §7 is checked by `check_numbers.py`.
- **Other changes:** title set ("When Spreading Suppliers Hurts: Regional Clusters in Supply-Network Cascades"), the four uncited references removed, the AI-use note switched on, and two display fixes to Figure 3 (in `make_figures.py`; no data changes).

Not confirmed, for the authors to check before submitting:
- **AI-use note.** It names Claude Opus 5.5 in Claude Code sessions, from the commit trailers. Two things are left out:
  - Any use of the Claude app, which the repo doesn't record.
  - Arjun's own AI use: his Track B commits also carry a Claude co-author trailer, but the note doesn't speak for him.

  Its closing sentence ("we checked the work, can present it without AI assistance") is the authors' own statement to make.
- **Abrupt collapse.** §5 and §8 still call L > 0 a hypothesis checked numerically, although Claim 1's proof gives L ≥ 1/K > 0 for km ≥ 2. Left as is on purpose; it understates rather than overstates.
- **Arjun's own drafts of §3 and §7,** if they exist only on his machine, are not reflected here. His last push was Dec 4.
