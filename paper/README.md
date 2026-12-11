# Report (LaTeX)

The course report: *Spiking Networks as Learned Sequential Tests for Early, Calibrated Suicide-Risk Alerts*.
This is a draft. It is longer than the 4–6 page limit on purpose and will be trimmed (see "Status" below).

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

The main text is two-column (a 6.875 in × 8.875 in text block, close to the CVPR template). The appendix is set in
one column.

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

- `\addcite{...}` (red): a citation still to be added, with a note on what to cite. Most are in the introduction and
  related work.
- `\authornote{...}` (blue): something for the author to check, e.g. the repository URL, the KDD 2023 annotation
  procedure and the AI tool declaration.

Set `\draftmarksfalse` in `main.tex` to hide both. Before submitting, list what is left with
`grep -n 'addcite\|authornote' sections/*.tex`.

## References to verify

`references.bib` holds the references from the proposal. These entries were added while writing and should be
checked against the original sources before submission:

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
- Length: about 21 pages of main text, against a limit of 4–6 pages excluding references. The appendix is
  allowed but is read only where the main text points to it, so the trim should move whole tables and figures to the
  appendix and keep a one-line pointer to each in the main text.
