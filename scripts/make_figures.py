#!/usr/bin/env python3
"""Make the figures for the slides, the mini report and report.md from the saved test predictions.

Usage (from the project folder):
    python3 scripts/make_figures.py . presentation/figures                      # C-SSRS (runs/, data/): slide figures
    python3 scripts/make_figures.py . figures/kdd2023 --dataset kdd2023         # KDD 2023 (runs_kdd2023/, data_kdd2023/)

scripts/build_report.py calls the same functions for every dataset with results.

Figures:
    recall_by_history.pdf  share of at-risk test users flagged, by how many posts they wrote (each model)
    score_growth.pdf       median size of the score |V_k| after k posts: SNN vs. B2 default vs. B2 oblivious
                           (score_growth_col.pdf: the same at the width of one column of the paper)
    onset_curve.pdf        (KDD 2023) mean calibrated risk p_ts around the onset post, at-risk vs. other users
    reliability.pdf        reliability diagrams of the risk probability at the decision point, raw and temperature-scaled
    training_curves.pdf    training and validation loss per epoch (SNN and its non-spiking twin), median over runs
    hypothesis_test.pdf    the proposal's rule: SNN advantage on F_lat and raw ECE per fold vs. one across-run SD
    ablations.pdf          F_lat and AUROC of the SNN and each ablation, mean ± SD over runs
Models whose results folder is missing are left out.
"""
import argparse
import glob
import json
import math
import sys
from pathlib import Path

import matplotlib
import matplotlib.ticker

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# Reference palette (dataviz skill): slots 1-3 are validated for colour-vision deficiency as a set; greys are neutral.
# A8 is a variant of the SNN: same hue, told apart by a hatch texture (bars) or a dashed line.
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
GREY_DARK, GREY_LIGHT = "#9b9a95", "#cfceca"
INK, INK_2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e6e5e0", "#ffffff"

MODELS = {  # label -> (run folder, colour, hatch)
    "SNN": ("main_proposal", BLUE, ""),
    "A8 (time-aware leak)": ("A8_timeleak", BLUE, "////"),
    "A1 (no spikes)": ("A1_nonspiking", GREY_DARK, ""),
    "B3 (last-post loss)": ("B3_final_ce_proposal", GREY_LIGHT, ""),
    "B2 oblivious": ("B2_sprt_tandem_oblivious", AQUA, ""),
    "B1 (running mean)": ("b1_logreg", ORANGE, ""),
}
CALIBRATION_MODELS = {  # label -> (run folder, colour, line style): the rule targets and B1
    "SNN": ("main_proposal", BLUE, "-"),
    "A1 (no spikes)": ("A1_nonspiking", GREY_DARK, "-"),
    "B1 (running mean)": ("b1_logreg", ORANGE, "-"),
    "B2 oblivious": ("B2_sprt_tandem_oblivious", AQUA, "-"),
    "B2 default": ("B2_sprt_tandem", AQUA, "--"),
}
RULE_ROWS = [  # (run folder, label, rule target?) for the hypothesis figure, top to bottom
    ("B2_sprt_tandem", "B2 default", True), ("B2_sprt_tandem_oblivious", "B2 oblivious", True),
    ("A1_nonspiking", "A1 (no spikes)", True), ("b1_logreg", "B1 (running mean)", False),
    ("B3_final_ce_proposal", "B3 (last-post loss)", False), ("A8_timeleak", "A8 (time-aware leak)", False)]
ABLATION_ROWS = [  # (run folder, label) for the ablation figure, top to bottom
    ("main_proposal", "SNN"), ("A1_nonspiking", "A1 (no spikes)"), ("A2_1layer", "A2 (1 layer)"),
    ("A2_norec", "A2 (no recurrence)"), ("A3_T1", "A3 (T = 1)"), ("A3_T8", "A3 (T = 8)"), ("A4_gamma1", "A4 (γ = 1)"),
    ("A6_robertabase", "A6 (roberta-base)"), ("A8_timeleak", "A8 (time-aware leak)")]
ERRORS = []   # figures that failed in make_all (build_report.py lists them as warnings)
DATASETS = {  # name -> (data folder, runs folder, history bins, bin labels, k_max for score growth)
    "cssrs": ("data", "runs", [0, 1, 3, 15, 10 ** 6], ["1 post", "2–3 posts", "4–15 posts", "16+ posts"], 80),
    "kdd2023": ("data_kdd2023", "runs_kdd2023", [0, 1, 3, 10, 10 ** 6],
                ["1 post", "2–3 posts", "4–10 posts", "11+ posts"], 30),
}


def style(ax):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=INK_2, labelsize=9, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def files(runs: Path, folder: str, kind: str) -> list:
    return sorted(glob.glob(str(runs / folder / "fold*_seed*" / f"test_{kind}.csv")))


def load(runs: Path, folder: str, kind: str) -> pd.DataFrame:
    found = files(runs, folder, kind)
    assert found, f"no test_{kind}.csv files in {runs / folder}"
    return pd.concat([pd.read_csv(f, dtype={"user_id": str}).assign(run=Path(f).parent.name) for f in found])


def available(runs: Path, models: dict) -> dict:
    return {k: v for k, v in models.items() if files(runs, v[0], "users")}


def recall_by_history(runs: Path, data: Path, out: Path, models: dict = MODELS, name: str = "recall_by_history",
                      bins=DATASETS["cssrs"][2], bin_labels=DATASETS["cssrs"][3]):
    models = available(runs, models)
    if not models:
        return None
    rows = []
    for label, (folder, colour, hatch) in models.items():
        u = load(runs, folder, "users")
        pos = u[u["y"] == 1]
        rec = pos.groupby(pd.cut(pos["K"], bins, labels=bin_labels), observed=False)["alarm"].mean()
        rows += [{"model": label, "colour": colour, "hatch": hatch, "bin": b, "recall": rec.loc[b]} for b in bin_labels]
    n_users = pd.read_csv(data / "users.csv").query("at_risk == 1")["n_posts"]
    n_bin = pd.cut(n_users, bins, labels=bin_labels).value_counts().reindex(bin_labels)
    df = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(7.6, 3.3))
    style(ax)
    width = 0.8 / (len(models) + 1)
    labels = list(models)
    for j, label in enumerate(labels):
        d = df[df["model"] == label]
        xs = [i + (j - (len(labels) - 1) / 2) * width for i in range(len(bin_labels))]
        ax.bar(xs, d["recall"].fillna(0) * 100, width=width, color=d["colour"].iloc[0], edgecolor=SURFACE,
               linewidth=1.2, hatch=d["hatch"].iloc[0] or None, label=label)
        for x, v in zip(xs, d["recall"]):
            if pd.notna(v):
                ax.text(x, v * 100 + 1.2, f"{v * 100:.0f}", ha="center", va="bottom", fontsize=7, color=INK_2)
    ax.set_xticks(range(len(bin_labels)))
    ax.set_xticklabels([f"{b}\n({n} at-risk users)" for b, n in zip(bin_labels, n_bin)], color=INK, fontsize=9)
    ax.set_ylabel("At-risk users flagged (%)", color=INK_2, fontsize=9)
    top = float(np.nanmax(df["recall"].to_numpy(float))) if df["recall"].notna().any() else 0.5
    ax.set_ylim(0, max(65, min(112, top * 100 + 12)))       # headroom for the value labels
    ax.set_yticks(range(0, 101, 20))
    ncol = len(labels) if len(labels) <= 4 else (len(labels) + 1) // 2   # more than 4 entries: two rows, so it fits
    ax.legend(ncol=ncol, frameon=False, fontsize=8, loc="lower left", bbox_to_anchor=(0, 1.0),
              handlelength=1.2, columnspacing=1.2, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None})
    fig.savefig(out / f"{name}.png", dpi=160)
    plt.close(fig)
    return out / f"{name}.png"


def score_growth(runs: Path, out: Path, k_max: int = 80, prefix: str = ""):
    series = {"SNN (leaky output neuron)": ("main_proposal", BLUE, "-"),
              "A8 (leak per day)": ("A8_timeleak", BLUE, ":"),
              "B2 default (adds every window)": ("B2_sprt_tandem", AQUA, "--"),
              "B2 oblivious (latest window only)": ("B2_sprt_tandem_oblivious", AQUA, "-")}
    series = {k: (prefix + v[0], v[1], v[2]) for k, v in series.items() if files(runs, prefix + v[0], "posts")}
    if not series:
        return None
    medians = {}
    for label, (folder, colour, ls) in series.items():
        p = load(runs, folder, "posts")
        medians[label] = p[p["k"] <= k_max].groupby("k")["V"].apply(lambda v: v.abs().median())
    # Two sizes from the same medians: a wide one (slides, report.md) and one that fits a column of the paper with
    # readable text (score_growth_col.pdf, without the end-of-line values, which would collide at that size).
    for name, size, fs, lw, end_labels in (("score_growth", (7.6, 3.2), 9, 2, True),
                                           ("score_growth_col", (3.3, 2.2), 7.5, 1.5, False)):
        fig, ax = plt.subplots(figsize=size)
        style(ax)
        if not end_labels:
            ax.tick_params(labelsize=fs - 1)
        for label, (folder, colour, ls) in series.items():
            med = medians[label]
            ax.plot(med.index, med.to_numpy(), color=colour, linestyle=ls, linewidth=lw, label=label)
            if end_labels:
                ax.text(med.index[-1] + 0.02 * k_max, med.iloc[-1], f"{med.iloc[-1]:.1f}", color=INK_2, fontsize=8,
                        va="center")
        ax.set_xlim(1, k_max * (1.08 if end_labels else 1.0))
        ax.set_ylim(0, None)
        ax.set_xlabel("Posts read (k)", color=INK_2, fontsize=fs)
        ax.set_ylabel(r"Median score size $|V_k|$", color=INK_2, fontsize=fs)
        ax.legend(frameon=False, fontsize=fs - 1, loc="upper left", labelcolor=INK)
        fig.tight_layout(pad=0.3 if not end_labels else 1.08)
        fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None})
        fig.savefig(out / f"{name}.png", dpi=160)
        plt.close(fig)
    return out / "score_growth.png"


def onset_curve(runs: Path, data: Path, out: Path, models: dict = MODELS, window: int = 4):
    """KDD 2023: mean calibrated risk p_ts at post k relative to each at-risk user's onset (k - onset = 0 is the first
    at-risk post), with the mean over all posts of not-at-risk users as a dashed reference per model."""
    users = pd.read_csv(data / "users.csv", dtype={"user_id": str})
    if "onset_post" not in users.columns:
        return None
    series = {k: v for k, v in available(runs, models).items() if files(runs, v[0], "posts")}
    if not series:
        return None
    onset = users.set_index("user_id")["onset_post"]
    fig, ax = plt.subplots(figsize=(7.6, 3.3))
    style(ax)
    rel = np.arange(-window, window + 1)
    lo, hi = 1.0, 0.0
    for label, (folder, colour, hatch) in series.items():
        p = load(runs, folder, "posts")
        p["onset"] = p["user_id"].map(onset)
        pos = p[p["onset"].notna()].assign(rel=lambda d: d["k"] - d["onset"])
        curve = pos[pos["rel"].between(-window, window)].groupby("rel")["p_ts"].mean().reindex(rel)
        ls = ":" if hatch else "-"
        ax.plot(rel, curve.to_numpy(), color=colour, linestyle=ls, linewidth=2, marker="o", markersize=4,
                label=label)
        neg = p[p["onset"].isna()]["p_ts"].mean()
        ax.axhline(neg, color=colour, linestyle="--", linewidth=1, alpha=0.6)
        lo, hi = min(lo, np.nanmin(curve.to_numpy(float)), neg), max(hi, np.nanmax(curve.to_numpy(float)), neg)
    ax.axvline(0, color=GREY_DARK, linewidth=1)
    ax.text(0.1, 0.02, "first at-risk post", color=INK_2, fontsize=8, transform=ax.get_xaxis_transform())
    ax.set_xticks(rel)
    ax.set_xlabel("Posts relative to the onset (k − onset)", color=INK_2, fontsize=9)
    ax.set_ylabel(r"Mean risk $\hat p_k$ (temperature-scaled)", color=INK_2, fontsize=9)
    pad = max(0.05, (hi - lo) * 0.15)                         # zoom to the data (a line chart)
    ax.set_ylim(max(0.0, lo - pad), min(1.0, hi + pad * 2))
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK, ncol=3)
    ax.text(1.0, -0.22, "dashed: mean over all posts of users never at risk", transform=ax.transAxes, ha="right",
            fontsize=7, color=INK_2)
    fig.tight_layout()
    fig.savefig(out / "onset_curve.pdf", metadata={"CreationDate": None})
    fig.savefig(out / "onset_curve.png", dpi=160)
    plt.close(fig)
    return out / "onset_curve.png"


def results(runs: Path, folder: str):
    f = runs / folder / "results.csv"
    if not f.exists():
        return None
    r = pd.read_csv(f)
    if "seed" not in r.columns:
        r["seed"] = 0
    return r


def save(fig, out: Path, name: str) -> Path:
    fig.savefig(out / f"{name}.pdf", metadata={"CreationDate": None})
    fig.savefig(out / f"{name}.png", dpi=160)
    plt.close(fig)
    return out / f"{name}.png"


def reliability(runs: Path, out: Path, prefix: str = "", n_bins: int = 10, min_users: int = 10):
    """Observed share at risk vs. mean predicted risk, in 10 equal-width bins of the probability at the decision point
    (the alarm post, or the last post), pooled over all runs (each test user once per seed). The same probability and
    bins as the ECE in report.md; bins with fewer than `min_users` pooled users are left out."""
    series = {k: (prefix + v[0], v[1], v[2]) for k, v in CALIBRATION_MODELS.items() if files(runs, prefix + v[0], "users")}
    if not series:
        return None
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.6), sharey=True)
    for ax, col, title in zip(axes, ("p_raw", "p_ts"), ("Raw: σ(V + log-prior)", "Temperature-scaled: σ(V/τ + log-prior)")):
        style(ax)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.plot([0, 1], [0, 1], color=GREY_LIGHT, linewidth=1.5, linestyle="--", label="perfect calibration")
        for label, (folder, colour, ls) in series.items():
            u = load(runs, folder, "users")
            b = np.minimum((u[col].to_numpy(float) * n_bins).astype(int), n_bins - 1)
            g = u.assign(bin=b).groupby("bin").agg(p=(col, "mean"), obs=("y", "mean"), n=("y", "size"))
            g = g[g["n"] >= min_users]
            r = results(runs, folder)
            ece = f" (ECE {r[f'ECE_{col}'].mean():.3f})" if r is not None and f"ECE_{col}" in r.columns else ""
            ax.plot(g["p"], g["obs"], color=colour, linestyle=ls, linewidth=2, marker="o", markersize=5,
                    markeredgecolor=SURFACE, markeredgewidth=1, label=label + ece)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_title(title, color=INK, fontsize=9, loc="left")
        ax.set_xlabel("Mean predicted risk in the bin", color=INK_2, fontsize=9)
        ax.legend(frameon=False, fontsize=7, loc="upper left", labelcolor=INK, handlelength=2.2)
    axes[0].set_ylabel("Share of these users at risk", color=INK_2, fontsize=9)
    fig.tight_layout()
    return save(fig, out, "reliability")


def training_curves(runs: Path, out: Path, prefix: str = ""):
    """Training and validation loss per epoch (median over runs, IQR band for validation) for the SNN and its non-spiking
    twin, which share the loss. Epochs reached by fewer than half of the runs are not drawn (early stopping)."""
    series = {"SNN": ("main_proposal", BLUE), "A1 (no spikes)": ("A1_nonspiking", GREY_DARK)}
    found = {k: (prefix + f, c) for k, (f, c) in series.items()
             if glob.glob(str(runs / (prefix + f) / "fold*_seed*" / "history.csv"))}
    if not found:
        return None
    fig, ax = plt.subplots(figsize=(7.6, 3.3))
    style(ax)
    eta = None
    best = {}
    for label, (folder, colour) in found.items():
        hs = [pd.read_csv(f) for f in sorted(glob.glob(str(runs / folder / "fold*_seed*" / "history.csv")))]
        h = pd.concat([d.assign(run=i) for i, d in enumerate(hs)])
        n_runs = len(hs)
        g = h.groupby("epoch")
        keep = g.size() >= n_runs / 2
        med, q1, q3 = g.median()[keep], g.quantile(0.25)[keep], g.quantile(0.75)[keep]
        ax.fill_between(med.index, q1["val_loss"], q3["val_loss"], color=colour, alpha=0.15, linewidth=0)
        ax.plot(med.index, med["val_loss"], color=colour, linewidth=2, label=f"{label}: validation")
        ax.plot(med.index, med["train_loss"], color=colour, linewidth=2, linestyle="--", label=f"{label}: training")
        r = results(runs, folder)
        if r is not None and "best_epoch" in r.columns:
            best[label] = float(r["best_epoch"].median())
        conf = sorted(glob.glob(str(runs / folder / "fold*_seed*" / "config.json")))
        if conf and eta is None:
            eta = json.loads(Path(conf[0]).read_text()).get("eta")
    if eta is not None:
        ref = (1 + eta) * math.log(2)
        ax.axhline(ref, color=GREY_DARK, linewidth=1, linestyle=":")
        ax.text(0.99, ref, f"V = 0 for everyone ({ref:.3f})", color=INK_2, fontsize=7, va="bottom", ha="right",
                transform=ax.get_yaxis_transform())
    if "SNN" in best:
        ax.axvline(best["SNN"], color=BLUE, linewidth=1, linestyle=":")
        ax.text(best["SNN"], 0.98, f" best epoch (median {best['SNN']:g})", color=INK_2, fontsize=7, va="top",
                transform=ax.get_xaxis_transform())
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("Epoch", color=INK_2, fontsize=9)
    ax.set_ylabel("Loss (LSEL + η · per-post CE), log scale", color=INK_2, fontsize=9)
    ax.legend(frameon=False, fontsize=7, loc="lower left", labelcolor=INK, ncol=2)   # empty corner: lines start high
    fig.tight_layout()
    return save(fig, out, "training_curves")


def hypothesis_test(runs: Path, out: Path, prefix: str = ""):
    """The proposal's rule per comparison model: the SNN's advantage on F_lat (SNN − model) and on raw ECE
    (model − SNN), so > 0 means the SNN is better; dots = fold means, diamond = mean over runs, bar = one across-run SD
    (the larger of the two models'). The rule is met against a model if its diamond is right of its bar in both
    panels (as in build_report.py)."""
    a = results(runs, prefix + "main_proposal")
    rows = [(prefix + f, lab, tgt, results(runs, prefix + f)) for f, lab, tgt in RULE_ROWS]
    rows = [r for r in rows if r[3] is not None]
    if a is None or not rows:
        return None
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 0.55 * len(rows) + 1.4), sharey=True)
    for ax, (met, higher, title) in zip(axes, (("Flat", True, "F_lat: SNN − model"),
                                                ("ECE_p_raw", False, "Raw ECE: model − SNN"))):
        style(ax)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.axvline(0, color=GREY_DARK, linewidth=1)
        for i, (folder, label, target, b) in enumerate(rows):
            sign = 1 if higher else -1
            fa, fb = a.groupby("fold")[met].mean(), b.groupby("fold")[met].mean()
            folds = sorted(set(fa.index) & set(fb.index))
            d_fold = sign * (fa.loc[folds].to_numpy(float) - fb.loc[folds].to_numpy(float))
            d_mean = sign * (np.nanmean(a[met]) - np.nanmean(b[met]))
            sd = max(np.nanstd(a[met], ddof=1), np.nanstd(b[met], ddof=1))
            colour = BLUE if target else GREY_DARK
            ax.scatter(d_fold, [i] * len(d_fold), s=22, color=colour, alpha=0.45, linewidths=0, zorder=3)
            ax.scatter([d_mean], [i], s=70, marker="D", color=colour, edgecolors=SURFACE, linewidths=1, zorder=4)
            if np.isfinite(sd):
                ax.plot([sd, sd], [i - 0.32, i + 0.32], color=INK_2, linewidth=2, zorder=2)
        ax.set_title(title + "  (> 0: SNN better)", color=INK, fontsize=9, loc="left")
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([lab + (" ★" if tgt else "") for _, lab, tgt, _ in rows], color=INK, fontsize=8)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
        ax.tick_params(axis="x", labelsize=8)
    axes[0].invert_yaxis()   # first row on top (the y axis is shared, so invert it once)
    fig.text(0.01, 0.01, "★ rule target. Dots: fold means; ◆: mean over runs; bar: one across-run SD (the larger of the "
             "two models').\nThe proposal's rule is met against a model if its ◆ is right of its bar in both panels.",
             color=INK_2, fontsize=7)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    return save(fig, out, "hypothesis_test")


def ablations(runs: Path, out: Path, prefix: str = ""):
    """F_lat and AUROC (all posts) of the SNN and each ablation, mean ± SD over runs, fold means as dots. Dashed line:
    the SNN's mean. Drawn once at least one ablation (besides A1/A8) or A1/A8 has results."""
    rows = [(lab, results(runs, prefix + f)) for f, lab in ABLATION_ROWS]
    rows = [(lab, r) for lab, r in rows if r is not None]
    if len(rows) < 2 or rows[0][0] != "SNN":
        return None
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 0.42 * len(rows) + 1.2), sharey=True)
    for ax, (met, title) in zip(axes, (("Flat", "F_lat"), ("auroc_all", "AUROC (all posts)"))):
        style(ax)
        ax.grid(axis="y", visible=False)
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.axvline(rows[0][1][met].mean(), color=BLUE, linewidth=1, linestyle="--", zorder=1)
        for i, (lab, r) in enumerate(rows):
            colour = BLUE if i == 0 else GREY_DARK
            folds = r.groupby("fold")[met].mean()
            ax.scatter(folds, [i] * len(folds), s=18, color=colour, alpha=0.4, linewidths=0, zorder=3)
            ax.errorbar(r[met].mean(), i, xerr=r[met].std(ddof=1) if len(r) > 1 else None, fmt="o", color=colour,
                        markersize=6, markeredgecolor=SURFACE, elinewidth=2, capsize=0, zorder=4)
        ax.set_title(title + " (mean ± SD; dots: folds)", color=INK, fontsize=9, loc="left")
        ax.set_yticks(range(len(rows)))
        ax.set_yticklabels([lab for lab, _ in rows], color=INK, fontsize=8)
        ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
        ax.tick_params(axis="x", labelsize=8)
    axes[0].invert_yaxis()   # SNN on top (shared y axis: invert once)
    fig.tight_layout()
    return save(fig, out, "ablations")


def make_all(root: Path, out_root: Path, out: Path, dataset: str, prefix: str = "") -> list:
    """Every figure for one dataset. prefix="smoke_" uses the smoke-test run folders. A figure that fails is skipped
    and recorded in ERRORS, so one broken figure never removes the others from the report."""
    data_dir, runs_dir, bins, bin_labels, k_max = DATASETS[dataset]
    data, runs = root / data_dir, out_root / runs_dir
    models = {k: (prefix + v[0], v[1], v[2]) for k, v in MODELS.items()}
    out.mkdir(parents=True, exist_ok=True)
    jobs = [("recall_by_history", lambda: recall_by_history(runs, data, out, models, bins=bins, bin_labels=bin_labels)),
            ("score_growth", lambda: score_growth(runs, out, k_max, prefix))]
    if dataset == "kdd2023":
        jobs.append(("onset_curve", lambda: onset_curve(runs, data, out, models)))
    jobs += [("reliability", lambda: reliability(runs, out, prefix)),
             ("training_curves", lambda: training_curves(runs, out, prefix)),
             ("hypothesis_test", lambda: hypothesis_test(runs, out, prefix)),
             ("ablations", lambda: ablations(runs, out, prefix))]
    made = []
    for name, job in jobs:
        try:
            made.append(job())
        except Exception as err:  # noqa: BLE001 - a figure must never block the others
            plt.close("all")
            ERRORS.append(f"{dataset}: figure {name} not made ({type(err).__name__}: {err})")
            print(ERRORS[-1], file=sys.stderr)
    return [m for m in made if m is not None]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", type=Path, help="project folder (contains the data folders and, by default, the runs)")
    ap.add_argument("out", type=Path, help="folder for the figures")
    ap.add_argument("--dataset", choices=sorted(DATASETS), default="cssrs")
    ap.add_argument("--out-root", type=Path, default=None, help="folder that contains the runs folders (default: root)")
    args = ap.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out_root = (args.out_root or args.root).resolve()
    out.mkdir(parents=True, exist_ok=True)
    data_dir, runs_dir, bins, bin_labels, k_max = DATASETS[args.dataset]
    data, runs = root / data_dir, out_root / runs_dir
    recall_by_history(runs, data, out, bins=bins, bin_labels=bin_labels)                 # all models (report)
    recall_by_history(runs, data, out, {k: v for k, v in MODELS.items() if not k.startswith(("A1", "A8"))},
                      name="recall_by_history_slides", bins=bins, bin_labels=bin_labels)  # slides: no ablations
    score_growth(runs, out, k_max)
    if args.dataset == "kdd2023":
        onset_curve(runs, data, out)
    for fig_fn in (reliability, training_curves, hypothesis_test, ablations):
        fig_fn(runs, out)
    print("figures written to", out)
