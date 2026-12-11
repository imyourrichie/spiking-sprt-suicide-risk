#!/usr/bin/env python3
"""Make the paper's tables (paper/tables/*.tex) and copy its figures (paper/figures/) from the results report.

Every number in the paper's tables is taken verbatim from report.md, which scripts/build_report.py computes from the
saved runs, so the paper and the report cannot disagree. Run build_report.py first if the runs changed.

Usage (from the project folder):
  python3 scripts/make_paper_tables.py [--report report.md] [--paper paper/]

Output is ASCII-only LaTeX (booktabs), so the paper compiles with pdfLaTeX (Overleaf's default) as well as XeLaTeX.
Each table file holds only the tabular; captions and labels are in paper/sections/*.tex.
"""
import argparse
import re
import shutil
from pathlib import Path

DATASETS = {"kdd2023": "KDD 2023", "cssrs": "Reddit C-SSRS"}
# Display names of the models (keys: the short names used in report.md)
NAMES = {
    "SNN": r"\textbf{SNN (ours)}", "SNN-v1": "SNN v1 (raw text)", "A1": "A1 non-spiking twin",
    "A8": "A8 leak per day", "A2 (1 layer)": "A2 one layer", "A2 (no R)": "A2 no recurrence",
    "A3 (T=1)": "A3 $T=1$", "A3 (T=8)": "A3 $T=8$", "A4 (γ=1)": r"A4 $\gamma=1$", "A6 (roberta-base)": "A6 roberta-base",
    "B1": "B1 logistic regression", "B2": "B2 SPRT-TANDEM", "B2-obl": "B2 SPRT-TANDEM obl.",
    "B3": "B3 last-post CE",
}
MAIN_ROWS = ["SNN", "A1", "A8", "B1", "B2", "B2-obl", "B3"]
ABL_ROWS = ["SNN", "A1", "A2 (1 layer)", "A2 (no R)", "A3 (T=1)", "A3 (T=8)", "A4 (γ=1)", "A6 (roberta-base)", "A8"]
SUBS = [("θ̂", r"$\hat\theta$"), ("β̄", r"$\bar\beta$"), ("±", r"$\pm$"), ("−", "$-$"), ("γ", r"$\gamma$"),
        ("τ", r"$\tau$"), ("η", r"$\eta$"), ("α", r"$\alpha$"), ("Δ", r"$\Delta$"), ("∞", r"$\infty$"),
        ("≤", r"$\le$"), ("≥", r"$\ge$"), ("×", r"$\times$"), ("₀", "$_0$"), ("₁", "$_1$"), ("₂", "$_2$"),
        ("→", r"$\to$"), ("≈", r"$\approx$"), ("⚠", ""), ("–", "--"), ("—", "---"), ("’", "'"), ("…", r"\ldots{}"),
        ("·", r"$\cdot$"), ("ρ", r"$\rho$"), ("ϑ", r"$\vartheta$"), ("σ", r"$\sigma$"), ("θ", r"$\theta$")]


# ---------------------------------------------------------------------------------------------------------------
# report.md -> {(dataset, subsection): [(label, header, rows)]}
# ---------------------------------------------------------------------------------------------------------------
def parse_report(path: Path) -> dict:
    out, ds, sub, label, buf = {}, None, None, "", []

    def flush():
        nonlocal buf
        if buf and ds and sub:
            cells = [[c.strip() for c in line.strip().strip("|").split("|")] for line in buf]
            out.setdefault((ds, sub), []).append((label, cells[0], cells[2:]))
        buf = []

    for line in path.read_text().splitlines():
        if line.startswith("|"):
            buf.append(line)
            continue
        flush()
        if line.startswith("## "):
            title = line[3:]
            ds = next((k for k, v in DATASETS.items() if title.startswith(v)), None)
            sub = None
        elif line.startswith("### "):
            sub, label = line[4:], ""
        elif line.strip():
            label = line.strip()
    flush()
    return out


def get(report: dict, ds: str, sub: str, index: int = 0, label: str = None):
    tables = next((t for (d, s), t in report.items() if d == ds and s.startswith(sub)), None)
    if tables is None:
        raise KeyError(f"{ds}: no section '{sub}' in the report")
    if label is not None:
        return next(t for t in tables if t[0].startswith(label))
    return tables[index]


def plain(name: str) -> str:
    return name.replace("**", "").strip()


# ---------------------------------------------------------------------------------------------------------------
# Markdown cell -> LaTeX (ASCII only)
# ---------------------------------------------------------------------------------------------------------------
def tex(cell: str) -> str:
    s = cell.strip()
    for a, b in (("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")):
        s = s.replace(a, b)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"`(.+?)`", r"\\texttt{\1}", s)
    s = re.sub(r"(?<![\w.)])-(?=\d)", "$-$", s)       # minus signs of numbers (not ranges such as 1-3)
    for a, b in SUBS:
        s = s.replace(a, b)
    s = s.replace("$$", "")                             # adjacent math pieces, e.g. $\gamma$$=$
    bad = sorted({c for c in s if ord(c) > 127})
    if bad:
        raise ValueError(f"non-ASCII characters {bad} in {cell!r}: add them to SUBS")
    return s


def model(name: str) -> str:
    return NAMES.get(plain(name), tex(plain(name)))


def metric(name: str) -> str:
    """Metric name with F_lat typeset as a symbol (tex() would escape its underscore)."""
    return tex(name.replace("F_lat", "FLAT")).replace("FLAT", r"$F_\mathrm{lat}$")


def tabular(colspec: str, header: list, blocks: list, size: str = r"\footnotesize") -> str:
    """blocks: [(block title or None, [row cells already in LaTeX])]."""
    n = len(header)
    L = [size, r"\setlength{\tabcolsep}{3.5pt}", rf"\begin{{tabular}}{{{colspec}}}", r"\toprule",
         " & ".join(header) + r" \\", r"\midrule"]
    for i, (title, rows) in enumerate(blocks):
        if title:
            if i:
                L.append(r"\midrule")
            L.append(rf"\multicolumn{{{n}}}{{l}}{{\textit{{{title}}}}} \\")
        L += [" & ".join(r) + r" \\" for r in rows]
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L) + "\n"


def pick(header: list, rows: list, columns: list, models: list = None) -> list:
    """Rows (in the order of `models`, if given) restricted to `columns` (header names), cells converted."""
    idx = [header.index(c) for c in columns]
    by_name = {plain(r[0]): r for r in rows}
    order = [m for m in (models or [plain(r[0]) for r in rows]) if m in by_name]
    return [[model(m)] + [tex(by_name[m][i]) for i in idx[1:]] for m in order]


# ---------------------------------------------------------------------------------------------------------------
# The tables
# ---------------------------------------------------------------------------------------------------------------
def t_data(R):
    rows_by = {}
    for ds in DATASETS:
        _, _, rows = get(R, ds, "Data")
        rows_by[ds] = {r[0]: r[1] for r in rows}
    keys = ["Users / posts", "At risk (users)", "User labels", "Posts per user", "Words per post", "Post labels",
            "Onset (first at-risk post)", "At-risk posts per at-risk user", "Timeline span",
            "Gap between a user's posts", "Truncated timelines", "Cleaning"]
    out = []
    for k in keys:
        cells = [rows_by[ds].get(k, "--") for ds in DATASETS]
        if all(c == "--" for c in cells):
            continue
        out.append([tex(k)] + [tex(c) if c != "--" else "--" for c in cells])
    # splits: "fit 393, val 131, cal 130, test 164; not-at-risk calibration users n0 per fold: [44, ...]"
    split = []
    for ds in DATASETS:
        s = rows_by[ds]["Splits (fold 0)"]
        nums = dict(re.findall(r"(fit|val|cal|test) (\d+)", s))
        n0 = sorted(set(re.findall(r"\d+", s.split("per fold:")[1])))
        split.append(f"{nums['fit']} / {nums['val']} / {nums['cal']} / {nums['test']}; $n_0={','.join(n0)}$")
    out.append(["Fit / val / cal / test users (fold 0); $n_0$"] + split)
    return tabular(r"p{0.24\linewidth}p{0.36\linewidth}p{0.32\linewidth}",
                   ["", "KDD 2023", "Reddit C-SSRS"], [(None, out)], size=r"\scriptsize")


def t_main(R):
    cols = ["Model", "F_lat", "F1", "Precision", "Recall", "FAR", "Posts to alarm", "AUROC@1", "AUROC@3", "AUROC@5",
            "AUROC (all)", "ECE (τ)"]
    head = ["Model", r"$F_\mathrm{lat}\uparrow$", r"$F_1\uparrow$", r"Prec.$\uparrow$", r"Recall$\uparrow$",
            r"FAR ($\alpha{=}0.1$)", r"Posts to alarm$\downarrow$", r"AUROC@1$\uparrow$", r"AUROC@3$\uparrow$",
            r"AUROC@5$\uparrow$", r"AUROC (all)$\uparrow$", r"ECE ($\tau$)$\downarrow$"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Main results")
        blocks.append((title, pick(h, rows, cols, MAIN_ROWS)))
    return tabular("l" + "c" * (len(cols) - 1), head, blocks)


def t_rule(R):
    head = ["Compared with", r"$F_\mathrm{lat}$: SNN adv. vs SD", r"$>$1 SD", "ECE: SNN adv. vs SD", r"$>$1 SD",
            "Rule"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Proposal's hypothesis rule")
        out = []
        for r in rows:
            name = r[0].replace(" (rule target)", "")
            target = "(rule target)" in r[0]
            out.append([model(name) + ("$^\\star$" if target else "")] + [tex(c) for c in r[1:]])
        blocks.append((title, out))
    return tabular("lccccc", head, blocks)


def t_onset(R):
    cols = ["Model", "F_lat (onset)", "Flagged by onset", "Flagged before onset", "Correct alarms by onset",
            "Lead (posts)", "Lead (days)", "Days to alarm"]
    head = ["Model", r"$F_\mathrm{lat}$ (onset)$\uparrow$", r"Flagged by onset$\uparrow$",
            r"Flagged before onset", r"Correct alarms by onset", "Lead (posts)", "Lead (days)", "Days to alarm"]
    _, h, rows = get(R, "kdd2023", "Earliness relative to the onset")
    return tabular("lccccccc", head, [(None, pick(h, rows, cols, MAIN_ROWS))])


def t_levels(R):
    _, h, rows = get(R, "kdd2023", "Recall by risk level")
    cols = ["Model", "All at-risk", "Ideation", "Behavior", "Attempt"]
    return tabular("lcccc", ["Model", "All at risk", "Ideation", "Behavior", "Attempt"],
                   [(None, pick(h, rows, cols, MAIN_ROWS))])


def t_calibration(R):
    cols = ["Model", "ECE raw", "ECE (τ)", "Brier raw", "Brier (τ)", "τ", "θ̂"]
    head = ["Model", r"ECE raw$\downarrow$", r"ECE ($\tau$)$\downarrow$", r"Brier raw$\downarrow$",
            r"Brier ($\tau$)$\downarrow$", r"$\tau$", r"$\hat\theta$"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Calibration")
        blocks.append((title, pick(h, rows, cols, MAIN_ROWS)))
    return tabular("lcccccc", head, blocks)


def t_far(R):
    head = ["Model", "FAR", r"$\mathbb{E}$[FAR] (guarantee)", "Predicted SD / run", "$z$", "Consistent",
            r"Runs $>\alpha$: obs. / pred."]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "False alarms and the")
        cols = ["Model", "FAR", "Expected FAR under the guarantee", "Predicted SD per run", "z",
                "Consistent with the guarantee", "Runs with FAR > α: observed / predicted"]
        blocks.append((title, pick(h, rows, cols, MAIN_ROWS + ABL_ROWS[2:8])))
    return tabular("lcccccc", head, blocks)


def t_far_groups(R):
    head = ["Model", "FAR Indicator", "FAR Supportive", "Miss rate", "FAR, short", "FAR, medium", "FAR, long"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "False alarms and the", index=1)
        out = []
        by = {plain(r[0]): r for r in rows}
        for m in MAIN_ROWS:
            if m not in by:
                continue
            r = by[m]
            parts = [p.split(": ")[1] for p in r[h.index("FAR by timeline length")].split("; ")]
            lengths = [p.split(": ")[0] for p in r[h.index("FAR by timeline length")].split("; ")]
            out.append([model(m), tex(r[1]), tex(r[2]), tex(r[3])] + [tex(p) for p in parts])
        blocks.append((f"{title} (timeline lengths: {', '.join(tex(x) for x in lengths)})", out))
    return tabular("lcccccc", head, blocks)


def t_cost(R):
    cols = ["Model", "Firing L1", "Firing L2", "SynOps / post", "Dense-equivalent MACs / post", "γ",
            "Half-life (posts or Δ0)", "Half-life (days)"]
    head = ["Model", "Firing L1", "Firing L2", "SynOps / post", "Dense-equiv. MACs / post", r"$\gamma$",
            "Half-life (posts or $\\Delta_0$)", "Half-life (days)"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Spiking activity")
        blocks.append((title, pick(h, rows, cols, ["SNN", "A1", "A8", "A2 (1 layer)", "A2 (no R)", "A3 (T=1)",
                                                   "A3 (T=8)", "A4 (γ=1)", "A6 (roberta-base)", "B3"])))
    return tabular("lccccccc", head, blocks)


def t_ablation(R):
    cols = ["Model", "F_lat", "AUROC@1", "AUROC (all)", "FAR", "Posts to alarm", "ECE raw", "ECE (τ)",
            "Ops / post beyond the input layer", "Synthetic check"]
    head = ["Model", r"$F_\mathrm{lat}\uparrow$", r"AUROC@1$\uparrow$", r"AUROC (all)$\uparrow$", "FAR",
            r"Posts to alarm$\downarrow$", r"ECE raw$\downarrow$", r"ECE ($\tau$)$\downarrow$", "Ops / post",
            "Synthetic check"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Ablations of the SNN")
        out = pick(h, rows, cols, ABL_ROWS)
        for r in out:
            r[-2] = (r[-2].replace(" additions (measured)", " add.").replace(" multiply-adds", " MAC"))
            r[-1] = re.sub(r" \(AUROC gain ([^;)]+)(; V does not drift)?\)",
                           lambda m: f" ({m.group(1)}{'; no drift' if m.group(2) else ''})", r[-1])
        blocks.append((title, out))
    return tabular("lccccccccl", head, blocks)


def t_ablation_delta(R):
    head = ["Ablation", r"$\Delta F_\mathrm{lat}$", r"$\Delta$AUROC (all)", r"$\Delta$AUROC@1", r"$\Delta$ECE raw",
            r"$\Delta$Posts to alarm"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Ablations of the SNN", index=1)
        out = []
        by = {plain(r[0]): r for r in rows}
        for m in ABL_ROWS[1:]:
            if m in by:
                cells = []
                for c in by[m][1:]:
                    # "-0.027 (2/5; p 0.252 / 0.438)" -> "-0.027 (2/5; .252/.438)"
                    c = re.sub(r"p (\d\.\d+) / (\d\.\d+)", lambda x: f"{x.group(1)[1:]}/{x.group(2)[1:]}", c)
                    cells.append(tex(c))
                out.append([model(m)] + cells)
        blocks.append((title, out))
    return tabular("lccccc", head, blocks)


def t_paired(R, ds):
    """One table per dataset: SNN minus each comparison model, with folds favouring the SNN and p-values."""
    metrics = ["F_lat", "F_lat (onset)", "AUROC (all)", "AUROC@1", "Recall", "Flagged by onset", "FAR",
               "Posts to alarm", "ECE raw", "ECE (τ)"]
    tables = next(t for (d, s), t in R.items() if d == ds and s.startswith("Paired comparisons"))
    comps = []
    for label, h, rows in tables:
        m = re.match(r"\*\*SNN vs (.+?)\*\*", label)
        if m and m.group(1) in MAIN_ROWS:
            comps.append((m.group(1), h, rows))
    head = ["Metric"] + [f"SNN $-$ {c}" for c, _, _ in comps]
    out = []
    for met in metrics:
        row, found = [metric(met)], False
        for c, h, rows in comps:
            r = next((r for r in rows if r[0] == met), None)
            if r is None:
                row.append("--")
                continue
            found = True
            d, folds, p_runs, p_folds = r[3], r[4], r[5], r[6]
            p = f"{p_runs[1:] if p_runs.startswith('0') else p_runs}/{p_folds[1:] if p_folds.startswith('0') else p_folds}"
            row.append(tex(f"{d} ({folds}; {p})"))
        if found:
            out.append(row)
    return tabular("l" + "c" * len(comps), head, [(None, out)], size=r"\scriptsize")


def t_training(R):
    cols = ["Model", "Best epoch", "Runs with best epoch ≤ 2", "Epochs run", "Minutes / run"]
    head = ["Model", "Best epoch (range)", r"Best epoch $\le 2$", "Epochs run", "Min / run"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Training behaviour")
        blocks.append((title, pick(h, rows, cols, ["SNN", "A1", "A8", "B2", "B2-obl", "B3"])))
    return tabular("lcccc", head, blocks)


def t_robust(R):
    cols = ["Model", "F_lat, K≥3", "AUROC, K≥3", "F_lat, reversed", "F_lat, shuffled", "AUROC, reversed",
            "AUROC, shuffled"]
    head = ["Model", r"$F_\mathrm{lat}$, $K\ge3$", r"AUROC, $K\ge3$", r"$F_\mathrm{lat}$ reversed",
            r"$F_\mathrm{lat}$ shuffled", "AUROC reversed", "AUROC shuffled"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Robustness")
        blocks.append((title, pick(h, rows, cols, MAIN_ROWS)))
    return tabular("lcccccc", head, blocks)


def t_postlevel(R):
    _, h, rows = get(R, "kdd2023", "Post-level analysis", index=0)
    head = ["Model", "$V_k$, all posts", "$e_k$, all posts", "$V_k$, at-risk users", "$e_k$, at-risk users"]
    return tabular("lcccc", head, [(None, pick(h, rows, h, MAIN_ROWS))])


def t_onset_curve(R):
    _, h, rows = get(R, "kdd2023", "Post-level analysis", index=1)
    head = ["Model"] + [tex(c) for c in h[1:]]
    return tabular("l" + "c" * (len(h) - 1), head, [(None, pick(h, rows, h, MAIN_ROWS))])


# ---- compact tables for the 6-page main text ------------------------------------------------------------------
COMPACT_ROWS = ["SNN", "A1", "B1", "B2", "B2-obl", "B3"]


def t_main_compact(R):
    """Both datasets, the columns the research question needs: earliness, false alarms, ranking, calibration."""
    cols = ["Model", "F_lat", "F1", "FAR", "Posts to alarm", "AUROC@1", "AUROC (all)"]
    head = ["Model", r"$F_\mathrm{lat}\uparrow$", r"$F_1\uparrow$", r"FAR", r"Posts to alarm$\downarrow$",
            r"AUROC@1$\uparrow$", r"AUROC (all)$\uparrow$", r"ECE raw$\downarrow$", r"ECE ($\tau$)$\downarrow$"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Main results")
        _, hc, crows = get(R, ds, "Calibration")
        cal = {plain(r[0]): r for r in crows}
        out = pick(h, rows, cols, COMPACT_ROWS)
        for r, m in zip(out, [m for m in COMPACT_ROWS if m in {plain(x[0]) for x in rows}]):
            r += [tex(cal[m][hc.index("ECE raw")]), tex(cal[m][hc.index("ECE (τ)")])]
        blocks.append((title, out))
    return tabular("l" + "c" * (len(head) - 1), head, blocks)


def t_rule_compact(R):
    """The pre-registered rule against its targets only; bold: advantage larger than one SD."""
    head = ["SNN vs.", r"$F_\mathrm{lat}$ adv.\ vs SD", r"ECE adv.\ vs SD", "Rule"]
    blocks = []
    for ds, title in DATASETS.items():
        _, h, rows = get(R, ds, "Proposal's hypothesis rule")
        out = []
        for r in rows:
            if "(rule target)" not in r[0]:
                continue
            name = r[0].replace(" (rule target)", "").strip()
            f, fy, e, ey, rule = r[1:6]
            f, e = tex(f), tex(e)
            out.append([tex(name), rf"\textbf{{{f}}}" if fy == "yes" else f,
                        rf"\textbf{{{e}}}" if ey == "yes" else e, tex(rule)])
        blocks.append((title, out))
    return tabular("lccc", head, blocks)


def t_ablation_compact(R):
    """Ablation minus SNN on both datasets side by side: mean paired difference (folds of 5 where the ablation is
    better); the p-values are in the full table of the appendix."""
    metrics = [("Δ F_lat", r"$\Delta F_\mathrm{lat}$"), ("Δ AUROC (all)", r"$\Delta$AUROC"),
               ("Δ ECE raw", r"$\Delta$ECE raw"), ("Δ Posts to alarm", r"$\Delta$Posts")]
    per = {}
    for ds in DATASETS:
        _, h, rows = get(R, ds, "Ablations of the SNN", index=1)
        per[ds] = (h, {plain(r[0]): r for r in rows})
    n = 1 + len(metrics) * len(DATASETS)
    L = [r"\footnotesize", r"\setlength{\tabcolsep}{3.5pt}", rf"\begin{{tabular}}{{l{'c' * (n - 1)}}}", r"\toprule",
         " & " + " & ".join(rf"\multicolumn{{{len(metrics)}}}{{c}}{{{t}}}" for t in DATASETS.values()) + r" \\",
         "".join(rf"\cmidrule(lr){{{2 + i * len(metrics)}-{1 + (i + 1) * len(metrics)}}}"
                 for i in range(len(DATASETS))),
         "Ablation & " + " & ".join(m[1] for _ in DATASETS for m in metrics) + r" \\", r"\midrule"]
    for m in ABL_ROWS[1:]:
        cells = []
        for ds in DATASETS:
            h, by = per[ds]
            for col, _ in metrics:
                if m in by and col in h:
                    c = re.sub(r"; p [^)]*\)", ")", by[m][h.index(col)])
                    cells.append(tex(c))
                else:
                    cells.append("--")
        if all(c == "--" for c in cells):
            continue
        L.append(model(m) + " & " + " & ".join(cells) + r" \\")
    L += [r"\bottomrule", r"\end{tabular}"]
    return "\n".join(L) + "\n"


TABLES = {"data": t_data, "main": t_main, "rule": t_rule, "onset": t_onset, "levels": t_levels,
          "calibration": t_calibration, "far": t_far, "far_groups": t_far_groups, "cost": t_cost,
          "ablation": t_ablation, "ablation_delta": t_ablation_delta, "training": t_training, "robust": t_robust,
          "postlevel": t_postlevel, "onset_curve": t_onset_curve,
          "paired_kdd2023": lambda R: t_paired(R, "kdd2023"), "paired_cssrs": lambda R: t_paired(R, "cssrs"),
          "main_compact": t_main_compact, "rule_compact": t_rule_compact, "ablation_compact": t_ablation_compact}
FIGURES = ["onset_curve", "recall_by_history", "score_growth", "score_growth_col", "reliability", "training_curves", "hypothesis_test",
           "ablations"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", type=Path, default=Path("report.md"))
    ap.add_argument("--paper", type=Path, default=Path("paper"))
    ap.add_argument("--figures", type=Path, default=Path("figures"))
    a = ap.parse_args()
    R = parse_report(a.report)
    (a.paper / "tables").mkdir(parents=True, exist_ok=True)
    (a.paper / "figures").mkdir(parents=True, exist_ok=True)
    made, skipped = [], []
    for name, fn in TABLES.items():
        try:
            body = fn(R)
        except (KeyError, StopIteration, ValueError, IndexError) as e:
            skipped.append(f"{name} ({type(e).__name__}: {e})")
            continue
        (a.paper / "tables" / f"{name}.tex").write_text(
            f"% Generated by scripts/make_paper_tables.py from {a.report.name}; do not edit by hand.\n" + body)
        made.append(name)
    copied = 0
    for ds in DATASETS:
        for f in FIGURES:
            src = a.figures / ds / f"{f}.pdf"
            if src.exists():
                shutil.copyfile(src, a.paper / "figures" / f"{ds}_{f}.pdf")
                copied += 1
    print(f"{len(made)} tables written to {a.paper / 'tables'}; {copied} figures copied to {a.paper / 'figures'}")
    for s in skipped:
        print("skipped:", s)


if __name__ == "__main__":
    main()
