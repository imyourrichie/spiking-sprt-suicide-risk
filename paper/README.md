# Report (LaTeX)

The course report: *Spiking Networks as Learned Sequential Tests for Early, Calibrated Suicide-Risk Alerts*.
The main text (abstract to AI tool declaration) fits in 6 pages; the references start on page 6 and the appendix
follows. The longer first draft, with everything in the main text, is kept at the git tag `report-long-draft`.

## Compile

**Overleaf.** Zip the *contents* of this folder (so that `main.tex` sits at the top level of the zip), then choose
New Project → Upload Project, and keep the default settings (pdfLaTeX; BibTeX runs automatically). Only standard
TeX Live packages are used and every `.tex`/`.bib` file is plain ASCII. The draft was compiled with Tectonic (below),
not yet on Overleaf itself.

**Locally.** Either of these, run inside this folder:

```bash
tectonic -X compile main.tex        # what the draft was tested with (no errors, no overfull boxes)
latexmk -pdf main.tex               # TeX Live / MacTeX
```

Build files (`main.pdf`, `*.aux`, `*.bbl`, `*.log`, ...) are not committed (see `../.gitignore`). Submit the PDF as
`lastname_report.pdf`.

## Layout

```
main.tex           preamble, title, the order of the sections
sections/          one file per section (00_abstract ... 10_statements, appendix)
tables/            GENERATED, do not edit: the tables, from the saved runs
figures/           GENERATED, do not edit: copies of ../figures/<dataset>/*.pdf, renamed <dataset>_<name>.pdf
references.bib     the bibliography (natbib, plainnat style, numbered citations)
```

The main text is two-column (a 6.875 in × 8.875 in text block, close to the CVPR template), with the heading spacing
of the NeurIPS style file. The appendix is set in one column.

## Regenerating the tables and figures

Every number in `tables/` comes from the saved runs. After any new run, rebuild from the repository root:

```bash
python3 scripts/build_report.py         # report.md and figures/ from runs*/
python3 scripts/make_paper_tables.py    # paper/tables/*.tex from report.md, and the figures copied to paper/figures/
```

`make_paper_tables.py` reads `report.md` and stops with an error if a table would contain a non-ASCII character.
Numbers quoted in the prose (in `sections/`) were checked by hand against `report.md` and must be updated by hand if
the runs change.

## Draft markers

Two commands mark open items, and they show in colour in the PDF:

- `\addcite{...}` (red): a citation still to be added, with a note on what to cite. None are left.
- `\authornote{...}` (blue): something for the author to check. One is left: the AI tool declaration.

Set `\draftmarksfalse` in `main.tex` to hide both. Before submitting, list what is left with
`grep -n 'addcite\|authornote' sections/*.tex`.

## References to verify

`references.bib` holds the references from the proposal. The 15 entries added on 2026-12-11 to fill the citation
gaps (from `dechoudhury2016shifts` to `deneve2008bayesian`, at the end of the file) had their DOIs checked against
Crossref (the arXiv one against arxiv.org). The KDD 2023 annotation details in the Data section were checked against
the paper's arXiv version (sections 3.2 and 3.3.1, Table 2). These entries, added earlier while writing, should still
be checked against the original sources before submission:

| Key | What it is |
|---|---|
| `lee2023kdd` | Lee et al., KDD 2023: the primary dataset's paper |
| `lee2023kddcode` | The KDD 2023 authors' code/data repository |
| `sprttandemcode` | SPRT-TANDEM-PyTorch, the base code of baseline B2 (commit `b97a011`) |
| `wald1945sequential` | Wald (1945), the SPRT |
| `neftci2019surrogate` | Neftci, Mostafa and Zenke (2019), surrogate gradients |
| `liu2019roberta` | Liu et al. (2019), RoBERTa (the encoder of ablation A6) |

## Status

- Required sections (course guideline §4.2) are all present: abstract, introduction and research question, related
  work, method, experimental setup, results, ablations, limitations and failure analysis, conclusion, references,
  contribution table and AI tool declaration. A data section and an appendix were added.
- Length: the main text, including the contribution table and the AI tool declaration, ends on page 6 (limit: 4–6
  pages excluding references), with every citation in place and the references starting on the same page. Keep it
  there: anything new in the main text has to replace something.
- The main text has three compact tables (`tables/main_compact`, `rule_compact`, `ablation_compact`, made by
  `make_paper_tables.py`) and one figure (`figures/kdd2023_score_growth_col.pdf`, the column-width version made by
  `scripts/make_figures.py`). Every other table and figure, the derivations and the setup details are in the
  appendix, and the main text points to each of them.
