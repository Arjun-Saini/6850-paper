# Final paper: Track A pieces (Dec 15, 2026)

Track A's (Kris's) parts of the final paper, as LaTeX that matches `exploratory/paper.tex` (natbib numbers, amsthm, booktabs). Arjun assembles the final paper; nothing here is the final main file.

| File | What | Status |
|---|---|---|
| `sections/abstract.tex` | Abstract | **Draft** by Track A for Arjun to adjust |
| `sections/sec1_intro.tex` | §1 Introduction | **Draft**; check the §7 summary bullet against your results |
| `sections/sec2_related.tex` | §2 Related work | Final from Track A |
| `sections/sec4_lemma_a.tex` | §4 Lemma A | Final from Track A |
| `sections/sec5_theorem_b.tex` | §5 Theorem B (incl. Corollary 2, one supplier moved) | Final from Track A |
| `sections/sec6_large_n.tex` | §6 Large-n limit | Final from Track A |
| `sections/sec8_conclusion.tex` | §8 Conclusion, limits, diversification as future work | **Draft** |
| `bibitems_track_a.tex` | 6 new `\bibitem` lines for §2 | Paste into `thebibliography` |
| `refs_track_a.bib` | BibTeX for all 12 sources cited in §2 | If you switch to BibTeX |
| `track_a_preview.tex` | Compiles everything above with placeholders for §3 and §7 | Page and reference check only |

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
Then `\input{sections/...}` in order. Labels the sections expect from §3 and §7 (rename if yours differ): `thm:abrupt` (Claim 1), `thm:closed` (Claim 2), `thm:mono` (Claim 3), `sec:model`, `sec:experiments`, `fig:keywindow` (Track B `figures/fig_key_window.pdf`). Labels they define: `sec:intro`, `sec:related`, `sec:lemmaA`, `sec:theoremB`, `sec:largen`, `sec:conclusion`.

## Page budget (limit: 10–15 pages, treated as strict)
`track_a_preview.tex` with one placeholder figure builds to 7 pages: title, abstract, §1, §2, §4–6, §8 and references. §2 and §4–6 are about 4.5 of those. That leaves about 8 pages for §3 and §7 with their figures.

## Numbers
Every number comes from a results file: base case from `final/track_b/results/b2_base_case.json` (= `final/track_a/results/theorem_b_base_case.json`); grid from `final/track_b/results/b2_settings.json`; R3 from `r3_unequal_clusters.json`; Lemma A from `final/track_a/results/lemma_a_*.json`; large n from `final/track_a/results/large_n.json`; diversification from `final/track_b/results/diversification.json`. One choice to make: §4 quotes the share of the (s, p) square where pairs are worst on Track A's grid (15.2%); plan.md's grid gives 754 of 3,500 (Track B `b1_grid.json`). Quote only one.
