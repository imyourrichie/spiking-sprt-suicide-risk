#!/usr/bin/env python3
"""Build report.md: the core results of every notebook, for every dataset, in one file for writing the paper.

It reads only what the notebooks save (runs*/<run_tag>/results.csv and each run's config.json, test_users.csv,
test_posts.csv), plus the prepared data (data*/users.csv, posts.csv, stats.json). Every notebook calls it in its last
cell, so the report always reflects all finished runs. The KDD 2023 per-user predictions (test_users.csv,
test_posts.csv) are not in the repository (IRB-governed data, see README); without them the parts that need them are
left out and the rest is unchanged. It can also be run by hand:

    python3 scripts/build_report.py                       # from the project folder -> report.md
    python3 scripts/build_report.py --smoke               # smoke-test runs (run tags smoke_*) -> report_smoke.md
    python3 scripts/build_report.py --root . --out-root /local/outputs --out report.md --no-figures

--root is the folder with data_kdd2023/ and data/; --out-root the folder with runs_kdd2023/ and runs/ (SNN_OUT).
"""
import argparse
import datetime
import itertools
import json
import math
import os
import platform
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", category=RuntimeWarning)

DATASETS = [
    dict(key="kdd2023", data="data_kdd2023", runs="runs_kdd2023",
         title="KDD 2023: bipolar / suicide-risk Reddit timelines (timestamps, post-level labels)"),
    dict(key="cssrs", data="data", runs="runs",
         title="Reddit C-SSRS, Gaur et al. 2019 (user-level labels, no timestamps)"),
]
MODELS = [  # run tag, short name, what it is, role, notebook
    ("main_proposal", "SNN", "Spiking SPRT, proposal settings (the method)", "method", "snn_spiking_sprt.ipynb"),
    ("main_regularized", "SNN-reg", "Spiking SPRT, regularized training preset", "variant",
     "snn_spiking_sprt.ipynb with SNN_PRESET=regularized"),
    ("main", "SNN-v1", "Spiking SPRT v1: proposal settings on the raw C-SSRS text (before the v2 text repair)", "variant",
     "snn_spiking_sprt.ipynb v1"),
    ("A1_nonspiking", "A1", "ablation: non-spiking twin (sigmoid units instead of spikes)", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A1"),
    ("A8_timeleak", "A8", "ablation: time-aware output leak, γ per median gap instead of per post", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A8"),
    ("A2_1layer", "A2 (1 layer)", "ablation: one LIF layer instead of two", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A2_1layer"),
    ("A2_norec", "A2 (no R)", "ablation: no recurrence (R_l = 0)", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A2_norec"),
    ("A3_T1", "A3 (T=1)", "ablation: 1 time step per post instead of 4", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T1"),
    ("A3_T8", "A3 (T=8)", "ablation: 8 time steps per post instead of 4", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T8"),
    ("A4_gamma1", "A4 (γ=1)", "ablation: output leak γ = 1 (no forgetting)", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A4"),
    ("A6_robertabase", "A6 (roberta-base)", "ablation: roberta-base encoder instead of MentalRoBERTa", "ablation",
     "snn_spiking_sprt.ipynb with SNN_VARIANT=A6"),
    ("b1_logreg", "B1", "baseline: logistic regression on the running mean of post vectors", "baseline",
     "b1_logreg_baseline.ipynb"),
    ("B2_sprt_tandem", "B2", "baseline: SPRT-TANDEM, TANDEM formula (authors' code)", "baseline",
     "b2_sprt_tandem.ipynb with B2_VARIANT=default"),
    ("B2_sprt_tandem_oblivious", "B2-obl", "baseline: SPRT-TANDEM, oblivious formula (authors' code)", "baseline",
     "b2_sprt_tandem.ipynb"),
    ("B3_final_ce_proposal", "B3", "baseline: the same SNN trained with cross-entropy on the last post only",
     "baseline", "b3_snn_full_timeline_ce.ipynb"),
]
REF = "main_proposal"
RULE_TARGETS = ("B2_sprt_tandem", "B2_sprt_tandem_oblivious", "A1_nonspiking")
# Ablations of the SNN in the order of the proposal (§6). A1 and A8 also appear in the main tables; the others only in
# the ablation section, the cost, training and false-alarm tables, so the main tables stay readable.
ABLATIONS = ("A1_nonspiking", "A2_1layer", "A2_norec", "A3_T1", "A3_T8", "A4_gamma1", "A6_robertabase", "A8_timeleak")
SECONDARY = ("A2_1layer", "A2_norec", "A3_T1", "A3_T8", "A4_gamma1", "A6_robertabase")

MAIN_COLS = [("Flat", "F_lat", 3), ("F1", "F1", 3), ("precision", "Precision", 3), ("recall", "Recall", 3),
             ("FAR", "FAR", 3), ("median_posts_to_alarm", "Posts to alarm", 1), ("auroc_at1_carry", "AUROC@1", 3),
             ("auroc_at3_carry", "AUROC@3", 3), ("auroc_at5_carry", "AUROC@5", 3), ("auroc_all", "AUROC (all)", 3),
             ("ECE_p_ts", "ECE (τ)", 3)]
ONSET_COLS = [("Flat_onset", "F_lat (onset)", 3), ("recall_by_onset", "Flagged by onset", 3),
              ("recall_before_onset", "Flagged before onset", 3), ("share_tp_by_onset", "Correct alarms by onset", 3),
              ("median_lead_posts", "Lead (posts)", 1), ("median_lead_days", "Lead (days)", 1),
              ("median_days_to_alarm", "Days to alarm", 1), ("FAR", "FAR", 3)]
LEVEL_COLS = [("recall", "All at-risk", 3), ("recall_Ideation", "Ideation", 3), ("recall_Behavior", "Behavior", 3),
              ("recall_Attempt", "Attempt", 3)]
CAL_COLS = [("ECE_p_raw", "ECE raw", 3), ("ECE_p_ts", "ECE (τ)", 3), ("Brier_p_raw", "Brier raw", 3),
            ("Brier_p_ts", "Brier (τ)", 3), ("tau", "τ", 2), ("theta", "θ̂", 2)]
SPIKE_COLS = [("firing_rate_l1", "Firing L1", 3), ("firing_rate_l2", "Firing L2", 3),
              ("synops_per_post", "SynOps / post", 0),
              ("dense_equiv_macs_per_post", "Dense-equivalent MACs / post", 0),
              ("dense_macs_per_post", "Input-layer MACs / post (W₁x, shared)", 0),
              ("gamma", "γ", 3), ("gamma_half_life_posts", "Half-life (posts or Δ0)", 1),
              ("gamma_half_life_days", "Half-life (days)", 1), ("beta_mean_l1", "β̄ L1", 3),
              ("beta_mean_l2", "β̄ L2", 3)]
ROBUST_COLS = [("Kge3_Flat", "F_lat, K≥3", 3), ("Kge3_FAR", "FAR, K≥3", 3), ("Kge3_auroc_all", "AUROC, K≥3", 3),
               ("untruncated_Flat", "F_lat, untruncated", 3), ("reversed_Flat", "F_lat, reversed", 3),
               ("shuffled_Flat", "F_lat, shuffled", 3), ("reversed_auroc_all", "AUROC, reversed", 3),
               ("shuffled_auroc_all", "AUROC, shuffled", 3)]
COMPARE = [("Flat", True), ("Flat_onset", True), ("auroc_all", True), ("auroc_at1_carry", True), ("recall", True),
           ("recall_by_onset", True), ("FAR", False), ("median_posts_to_alarm", False), ("ECE_p_raw", False),
           ("ECE_p_ts", False)]
ABL_COLS = [("Flat", "F_lat", 3), ("auroc_at1_carry", "AUROC@1", 3), ("auroc_all", "AUROC (all)", 3),
            ("FAR", "FAR", 3), ("median_posts_to_alarm", "Posts to alarm", 1), ("ECE_p_raw", "ECE raw", 3),
            ("ECE_p_ts", "ECE (τ)", 3), ("tau", "τ", 2)]
ABL_DIFFS = [("Flat", True), ("auroc_all", True), ("auroc_at1_carry", True), ("ECE_p_raw", False),
             ("median_posts_to_alarm", False)]
NAMES = {k: v for k, v, _ in MAIN_COLS + ONSET_COLS + LEVEL_COLS + CAL_COLS + SPIKE_COLS + ROBUST_COLS}
NAMES.update({"recall": "Recall", "ECE_p_raw": "ECE raw"})
DEC = {k: d for k, _, d in MAIN_COLS + ONSET_COLS + LEVEL_COLS + CAL_COLS + SPIKE_COLS + ROBUST_COLS}

GLOSSARY = r"""
* **Task.** Read a user's posts in order; after each post $k$ decide whether to raise an alarm. A user is *at risk*
  if labelled Ideation, Behavior or Attempt (C-SSRS: user label; KDD 2023: any post at that level, "ever at risk").
* **Score.** Every model outputs a running score $V_k$ (for the SNN, the potential of the leaky output neuron, trained
  to estimate the log-likelihood ratio). An alarm is raised at the first $k$ with $V_k > \hat\theta$.
* **Threshold $\hat\theta$** (conformal risk control): from the peak scores $\max_k V_k$ of the not-at-risk
  calibration users, the smallest threshold with $\frac{n_0}{n_0+1}\hat R(\theta) + \frac{1}{n_0+1} \le \alpha$; the
  expected false-alarm rate of a new not-at-risk user is then at most $\alpha$ (= 0.10).
* **FAR** = share of not-at-risk test users ever flagged (the guarantee is on its expectation). **Recall** = share of
  at-risk users ever flagged (miss rate = 1 − recall). **F1** from these alarms.
* **Expected FAR under the guarantee.** The rule allows $k = \lfloor \alpha(n_0+1) - 1 \rfloor$ calibration peaks
  above $\hat\theta$, so for exchangeable users with continuous scores the FAR of a new not-at-risk user is
  $(k+1)/(n_0+1)$ on average ($n_0 = 44$: $k = 3$, $4/45 = 0.089$; $n_0 = 33$: $k = 2$, $3/34 = 0.088$). Given the
  calibration users it is $\mathrm{Beta}(k+1,\, n_0-k)$, and the $m$ not-at-risk test users of a fold add binomial
  noise, so a run's FAR is beta-binomial / $m$: this gives the predicted SD per run and the predicted share of runs
  above α. **z** = (mean of the fold-mean FARs − expected FAR) / (predicted SD / √folds), treating the folds as
  independent (they share no test users; their calibration users overlap). z ≥ 1.645 would put the observed FAR
  significantly above what the guarantee allows (one-sided, 5%).
* **$F_\text{lat}$** (eRisk) = $F_1 \cdot (1 - \operatorname{median}_{TP}\,\mathrm{pen}(k))$, with
  $\mathrm{pen}(k) = -1 + 2/(1 + e^{-p(k-1)})$ and $p$ set so that $\mathrm{pen} = 0.5$ at the median timeline
  ($p = \ln 3/7$ on C-SSRS, $\ln 3/6$ on KDD 2023).
* **Posts to alarm** = median alarm post $k$ over correctly flagged users.
* **AUROC@k** = AUROC of $V_k$ after $k$ posts (users with fewer posts carry their last score forward);
  **AUROC (all)** uses each user's last score.
* **ECE** (10 bins) and **Brier** of the risk probability at the decision point (alarm post, or the last post):
  raw $\hat p = \sigma(V + \log\frac{\rho}{1-\rho})$ and temperature-scaled $\sigma(V/\tau + \ldots)$, $\tau$ fit on
  validation users.
* **Onset (KDD 2023).** The user's first post labelled at risk. **Lead** = onset post − alarm post (> 0: before the
  onset). **Flagged by onset** = share of at-risk users flagged at or before their onset post. **Flagged before
  onset** = among at-risk users whose first post is not yet at risk, the share flagged strictly before the onset
  (compare with FAR: an early alarm on a not-at-risk-yet timeline can be luck). **$F_\text{lat}$ (onset)** counts the
  delay from the onset: $\mathrm{pen}(\max(k - k_\text{onset} + 1, 1))$. **Days to alarm** = days from the first
  post to a correct alarm.
* **Post-level AUROC (KDD 2023).** AUROC of the per-post score against the post's own label, over all test posts and
  within at-risk users only. $e_k$ is the SNN's per-post evidence; $V_k$ the accumulated score.
* **SynOps / post** = spike-driven additions per post beyond the input layer (through $W_\ell$ for $\ell \ge 2$, $R_\ell$
  and the readout), measured on the test users. **Dense-equivalent MACs / post** = the multiply-adds the same parts
  need when every unit sends a real value, $T h^2 \big((L-1) + L\cdot\mathbf 1[\text{recurrent}]\big) + h$: what the
  non-spiking twin (A1) actually computes, and what the spiking models would compute without spikes. **Input-layer
  MACs / post** = $W_1 x_k$ ($d \cdot h$, once per post), the same for all of them. The frozen encoder, which every
  model shares, costs far more than either (roughly $10^{10}$ multiply-adds per post for a RoBERTa-base pass over a
  typical post), so these counts compare the sequential models only. Firing rate = spikes per neuron per time step.
* **Ablations** (one change each, same data, folds, seeds and threshold rule as the SNN): A1 non-spiking twin; A2 one
  layer / no recurrence; A3 $T = 1$ / $T = 8$ time steps per post; A4 $\gamma = 1$ (no forgetting); A6 roberta-base
  instead of MentalRoBERTa; A8 time-aware output leak (KDD 2023). **Synthetic check**: before training, each variant
  must learn to accumulate evidence on synthetic users (AUROC after 10 posts > AUROC after 1 post + 0.10 and > 0.75,
  and $V$ drifting up for at-risk and down for other users); the main model must pass it, an ablation's miss is
  reported.
* **Statistics.** Mean ± SD over runs (5 folds × 3 seeds; B1 is deterministic: 5 folds). Paired comparisons use the
  exact two-sided Wilcoxon signed-rank test over the 15 runs (pairs = same fold and seed) and over the 5 fold means.
  Runs of the same fold share their test users, so the 15-run p-values overstate certainty; the fold-level ones are
  conservative (the smallest possible two-sided p with 5 pairs is 0.0625).
""".strip("\n")


# ----------------------------------------------------------------------------------------------------------------------
def fmt(v, d=3) -> str:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "–"
    if not np.isfinite(v):
        return "∞" if v == np.inf else "–"
    return f"{v:,.{d}f}" if d == 0 else f"{v:.{d}f}"


def ms(series, d=3) -> str:
    raw = pd.to_numeric(pd.Series(series), errors="coerce").dropna()
    if len(raw) and np.isinf(raw).all():
        return "∞" if (raw > 0).all() else "–"      # e.g. the half-life of γ = 1 (A4: nothing is forgotten)
    s = raw.replace([np.inf, -np.inf], np.nan).dropna()
    if s.empty:
        return "–"
    return fmt(s.iloc[0], d) if len(s) == 1 else f"{fmt(s.mean(), d)} ± {fmt(s.std(ddof=1), d)}"


def table(header, rows) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def signed_rank_exact(a, b) -> float:
    """Exact two-sided Wilcoxon signed-rank test (zero differences dropped, ties share their average rank)."""
    d = np.asarray(a, float) - np.asarray(b, float)
    d = d[~np.isnan(d) & (d != 0)]
    if len(d) == 0 or len(d) > 20:
        return float("nan")
    r = pd.Series(np.abs(d)).rank(method="average").to_numpy()
    t_obs, centre = r[d > 0].sum(), r.sum() / 2
    t_all = np.array(list(itertools.product([0, 1], repeat=len(d)))) @ r
    return float(np.mean(np.abs(t_all - centre) >= abs(t_obs - centre) - 1e-12))


def auroc(y, s) -> float:
    y, s = np.asarray(y, int), np.asarray(s, float)
    ok = ~np.isnan(s)
    y, s = y[ok], s[ok]
    n1 = int(y.sum())
    n0 = len(y) - n1
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = pd.Series(s).rank(method="average").to_numpy()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def has(res: pd.DataFrame, col: str) -> bool:
    return col in res.columns and pd.to_numeric(res[col], errors="coerce").notna().any()


def core(models: dict) -> dict:
    """The models of the main tables: everything except the ablations that only the ablation section shows."""
    return {k: v for k, v in models.items() if k not in SECONDARY}


def dense_equiv_macs(conf: dict) -> float:
    """Multiply-adds per post of the recurrent SNN's parts beyond the input layer if every unit sent a real value:
    per time step W_l for l >= 2 and R_l (if recurrent), each h x h; plus the readout w^T r_k once per post.
    The same parts the SynOps count covers (spike_summary in the notebook)."""
    T, h, L = int(conf["T"]), int(conf["hidden"]), int(conf["n_layers"])
    rec = str(conf["recurrent"]).lower() in ("true", "1")
    return float(T * h * h * ((L - 1) + (L if rec else 0)) + h)


def betabinom_pmf(m: int, a: float, b: float) -> np.ndarray:
    """P(X = x), x = 0..m, for X ~ BetaBinomial(m, a, b)."""
    lg = math.lgamma
    lbeta = lambda p, q: lg(p) + lg(q) - lg(p + q)
    return np.array([math.exp(lg(m + 1) - lg(x + 1) - lg(m - x + 1) + lbeta(x + a, m - x + b) - lbeta(a, b))
                     for x in range(m + 1)])


def far_under_guarantee(n0: int, m: int, alpha: float):
    """Distribution of a run's test FAR if the guarantee's assumptions hold (exchangeable users, continuous scores):
    the threshold lets k = floor(alpha (n0+1) - 1) calibration peaks exceed it, so the FAR of a new user given the
    calibration users is Beta(k+1, n0-k), and m test users add binomial noise. Returns (mean, sd, P(FAR > alpha))."""
    k = math.floor(alpha * (n0 + 1) - 1 + 1e-9)
    if k < 0 or m < 1:                  # threshold +inf: no alarms at all
        return 0.0, 0.0, 0.0
    pmf = betabinom_pmf(m, k + 1, n0 - k)
    far = np.arange(m + 1) / m
    mean = float(pmf @ far)
    return mean, float(math.sqrt(max(pmf @ far ** 2 - mean ** 2, 0.0))), float(pmf[far > alpha + 1e-12].sum())


# ----------------------------------------------------------------------------------------------------------------------
def load_models(runs_dir: Path, prefix: str) -> dict:
    """run tag -> dict(res, conf, ...) for every run folder with a results.csv."""
    found = {}
    if not runs_dir.exists():
        return found
    known = {t for t, *_ in MODELS}
    for d in sorted(p for p in runs_dir.iterdir() if p.is_dir() and (p / "results.csv").exists()):
        name = d.name
        if prefix:
            if not name.startswith(prefix):
                continue
            tag = name[len(prefix):]
        else:
            if name.startswith("smoke"):
                continue
            tag = name
        res = pd.read_csv(d / "results.csv")
        if "seed" not in res.columns:
            res["seed"] = 0
        confs = sorted(d.glob("fold*_seed*/config.json"))
        conf = json.loads(confs[0].read_text()) if confs else {}
        if "gamma" in res.columns and all(k in conf for k in ("T", "hidden", "n_layers", "recurrent")):
            res["dense_equiv_macs_per_post"] = dense_equiv_macs(conf)     # SNN family: from the architecture
        syn_f = d / "synthetic_check.json"
        syn = json.loads(syn_f.read_text()) if syn_f.exists() else None
        meta = next((m for m in MODELS if m[0] == tag), (tag, tag, "other run (not in the model list)", "other", "?"))
        found[tag] = dict(tag=tag, folder=name, dir=d, res=res, conf=conf, short=meta[1], what=meta[2],
                          role=meta[3], notebook=meta[4], known=tag in known, synthetic=syn)
    order = [t for t, *_ in MODELS]
    return dict(sorted(found.items(), key=lambda kv: (order.index(kv[0]) if kv[0] in order else 99, kv[0])))


def expected_runs(m) -> int:
    c = m["conf"]
    folds = c.get("folds") or sorted(m["res"]["fold"].unique())
    seeds = c.get("seeds") or [0]
    return len(folds) * len(seeds)


def models_table(models: dict, cols, note_missing=True) -> str:
    rows = []
    for m in models.values():
        res = m["res"]
        rows.append([f"**{m['short']}**" if m["tag"] == REF else m["short"], len(res)]
                    + [ms(res[c], d) if c in res.columns else "–" for c, _, d in cols])
    return table(["Model", "Runs"] + [n for _, n, _ in cols], rows)


# ----------------------------------------------------------------------------------------------------------------------
def data_section(ds: dict, data_dir: Path) -> list:
    out = []
    uf, pf = data_dir / "users.csv", data_dir / "posts.csv"
    if not (uf.exists() and pf.exists()):
        return [f"_No prepared data in `{data_dir.name}/`._"]
    users = pd.read_csv(uf, dtype={"user_id": str})
    posts = pd.read_csv(pf, keep_default_na=False, dtype={"user_id": str, "text": str})
    K = users["n_posts"]
    words = posts["n_words"] if "n_words" in posts.columns else posts["text"].str.split().str.len()
    rows = [["Users / posts", f"{len(users):,} / {len(posts):,}"],
            ["At risk (users)", f"{int(users['at_risk'].sum())} ({100 * users['at_risk'].mean():.1f}%)"],
            ["User labels", ", ".join(f"{k} {v}" for k, v in users["label"].value_counts().items())],
            ["Posts per user", f"median {K.median():g} (IQR {K.quantile(.25):g}–{K.quantile(.75):g}), "
                               f"max {K.max()}; {int((K <= 3).sum())} users with ≤ 3 posts, {int((K == 1).sum())} with 1"],
            ["Words per post", f"median {words.median():g}, 90th percentile {words.quantile(.9):g}"]]
    if "post_label" in posts.columns:
        rows.append(["Post labels", ", ".join(f"{k} {v}" for k, v in posts["post_label"].value_counts().items())])
    if "onset_post" in users.columns:
        on = users.loc[users["at_risk"] == 1, "onset_post"]
        rows.append(["Onset (first at-risk post)", f"median post {on.median():g}; at post 1 for {int((on == 1).sum())} "
                                                   f"of {len(on)} at-risk users ({100 * (on == 1).mean():.0f}%)"])
        rows.append(["At-risk posts per at-risk user", f"median {users.loc[users['at_risk'] == 1, 'n_posts_at_risk'].median():g}"])
    if "span_days" in users.columns:
        rows.append(["Timeline span", f"median {users['span_days'].median():.0f} days"])
        rows.append(["Gap between a user's posts", f"median of user medians {users['median_gap_days'].median():.1f} days"])
    if "timeline_truncated" in users.columns and users["timeline_truncated"].sum():
        rows.append(["Truncated timelines", int(users["timeline_truncated"].sum())])
    role_cols = [c for c in users.columns if c.startswith("role_f")]
    if role_cols:
        n0 = [int(((users[c] == "cal") & (users["at_risk"] == 0)).sum()) for c in role_cols]
        sizes = users[role_cols[0]].value_counts()
        rows.append(["Splits (fold 0)", ", ".join(f"{r} {sizes.get(r, 0)}" for r in ("fit", "val", "cal", "test"))
                     + f"; not-at-risk calibration users n0 per fold: {n0}"])
    stats_f = data_dir / "stats.json"
    if stats_f.exists():
        st = json.loads(stats_f.read_text())
        rows.append(["Cleaning", f"{st['rows_in_source']:,} source rows; {st['duplicate_rows_dropped']} duplicate rows "
                                 f"dropped ({st['duplicate_pairs_label_conflict']} with conflicting labels: the more "
                                 f"severe kept); posts {st.get('first_post', '')[:10]} to {st.get('last_post', '')[:10]}"])
    out.append(table(["", ""], rows))
    readme = data_dir / "README.md"
    if readme.exists():
        out.append(f"\nDetails and known issues: `{data_dir.name}/README.md`.")
    return out


def setup_section(models: dict) -> list:
    ref = models.get(REF) or next(iter(models.values()))
    c = ref["conf"]
    if not c:
        return []
    keys = [("encoder_name", "Encoder (frozen)"), ("hidden", "Neurons per layer h"), ("n_layers", "LIF layers"),
            ("T", "Time steps per post T"), ("eta", "η (per-post loss weight)"), ("lr", "Learning rate"),
            ("input_dropout", "Input dropout"), ("gamma_init", "Initial γ"), ("batch_size", "Batch size (users)"),
            ("max_epochs", "Max epochs"), ("patience", "Early-stopping patience"), ("alpha", "α (false-alarm level)"),
            ("latency_p", "Latency penalty p"), ("time_ref_days", "Δ0 for A8 (days)"), ("folds", "Folds"),
            ("seeds", "Seeds"), ("torch", "PyTorch"), ("device", "Device")]
    rows = [[n, c[k] if not isinstance(c[k], float) else f"{c[k]:.4g}"] for k, n in keys if k in c and c[k] is not None]
    return [f"From `{ref['folder']}/fold*/config.json` ({ref['short']}):", "", table(["Setting", "Value"], rows)]


def runs_section(models: dict) -> list:
    rows = []
    for m in models.values():
        c = m["conf"]
        n, exp = len(m["res"]), expected_runs(m)
        rows.append([m["short"], f"`{m['folder']}`", m["what"], f"{n}/{exp}" + ("" if n >= exp else " ⚠"),
                     c.get("encoder_name", "–"), c.get("torch", "–"), m["notebook"]])
    # No dates here: file times are checkout times in a fresh clone. The date of every test-set run is in
    # CHANGES_FROM_PROPOSAL.md, section 8.
    return [table(["Model", "Folder", "What", "Runs", "Encoder", "PyTorch", "Notebook"], rows),
            "", "Dates of every test-set run: `CHANGES_FROM_PROPOSAL.md`, section 8."]


def compare_section(models: dict) -> list:
    if REF not in models:
        return ["_No SNN results (`main_proposal`) yet: comparisons skipped._"]
    a = models[REF]["res"]
    out = []
    for tag, m in models.items():
        if tag == REF:
            continue
        b = m["res"]
        rows = []
        for met, higher in COMPARE:
            if not (has(a, met) and has(b, met)):
                continue
            fa, fb = a.groupby("fold")[met].mean(), b.groupby("fold")[met].mean()
            folds = sorted(set(fa.index) & set(fb.index))
            fa, fb = fa.loc[folds].to_numpy(float), fb.loc[folds].to_numpy(float)
            better = int(((fa > fb) if higher else (fa < fb)).sum())
            p_runs = float("nan")
            if a["seed"].nunique() > 1 and b["seed"].nunique() > 1:
                j = a[["fold", "seed", met]].merge(b[["fold", "seed", met]], on=["fold", "seed"], suffixes=("_a", "_b"))
                p_runs = signed_rank_exact(j[met + "_a"], j[met + "_b"])
            d = DEC.get(met, 3)
            rows.append([NAMES.get(met, met), ms(a[met], d), ms(b[met], d),
                         fmt(np.nanmean(a[met]) - np.nanmean(b[met]), d),
                         f"{better}/{len(folds)}", fmt(p_runs), fmt(signed_rank_exact(fa, fb))])
        if rows:
            out += [f"**SNN vs {m['short']}** ({m['what']})", "",
                    table(["Metric", "SNN", m["short"], "SNN − " + m["short"], "Folds favouring SNN", "p (runs)",
                           "p (folds)"], rows), ""]
    return out


def rule_section(models: dict) -> list:
    """The proposal's success rule as implemented in b2_sprt_tandem.ipynb §9: the SNN beats the comparison model by
    more than one across-run SD (the larger of the two models' SDs) on F_lat and on raw ECE."""
    if REF not in models:
        return []
    a = models[REF]["res"]
    rows = []
    for tag in RULE_TARGETS + tuple(t for t in models if t not in RULE_TARGETS and t != REF):
        if tag not in models:
            continue
        b = models[tag]["res"]
        cells, ok = [], True
        for met, higher in (("Flat", True), ("ECE_p_raw", False)):
            if not (has(a, met) and has(b, met)):
                cells += ["–", "–"]
                ok = False
                continue
            gap = (np.nanmean(a[met]) - np.nanmean(b[met])) * (1 if higher else -1)
            sd = max(np.nanstd(a[met], ddof=1), np.nanstd(b[met], ddof=1))
            cells += [f"{fmt(gap)} vs {fmt(sd)}", "yes" if gap > sd else "no"]
            ok = ok and gap > sd
        rows.append([models[tag]["short"] + (" (rule target)" if tag in RULE_TARGETS else "")] + cells
                    + ["**met**" if ok else "not met"])
    if not rows:
        return []
    return ["The proposal's hypothesis is that the SNN beats SPRT-TANDEM (B2) and the non-spiking twin (A1) on "
            "F_lat and on calibration. Rule (as in `b2_sprt_tandem.ipynb` §9): the SNN's mean advantage exceeds one "
            "across-run SD (the larger of the two models' SDs) on F_lat and on raw ECE. Other models are listed for "
            "reference.", "",
            table(["Compared with", "F_lat: SNN advantage vs SD", "F_lat beats by > 1 SD",
                   "ECE: SNN advantage vs SD", "ECE beats by > 1 SD", "Rule"], rows)]


def far_check(m: dict) -> pd.DataFrame:
    """Per run: observed FAR and its distribution under the guarantee (needs n0_cal and the run's test_users.csv)."""
    res, alpha = m["res"], m["conf"].get("alpha", 0.1)
    rows = []
    for _, r in res.iterrows():
        f = m["dir"] / f"fold{int(r['fold'])}_seed{int(r['seed'])}" / "test_users.csv"
        n0 = r.get("n0_cal", np.nan)
        if not f.exists() or pd.isna(n0) or pd.isna(r.get("FAR", np.nan)):
            continue
        n_neg = int((pd.read_csv(f, usecols=["y"])["y"] == 0).sum())
        exp, sd, p_above = far_under_guarantee(int(n0), n_neg, alpha)
        rows.append(dict(fold=r["fold"], FAR=float(r["FAR"]), n0=int(n0), m=n_neg, exp=exp, sd=sd, p_above=p_above))
    return pd.DataFrame(rows)


def far_summary(m: dict):
    """(expected FAR, predicted SD per run, z, observed share > α, predicted share > α, n0, m) or None."""
    fc = far_check(m)
    if fc.empty:
        return None
    alpha = m["conf"].get("alpha", 0.1)
    fold_means = fc.groupby("fold")["FAR"].mean()
    sd_run = float(np.sqrt((fc["sd"] ** 2).mean()))
    z = (fold_means.mean() - fc["exp"].mean()) / (sd_run / np.sqrt(len(fold_means))) if sd_run > 0 else np.nan
    return dict(exp=fc["exp"].mean(), sd=sd_run, z=float(z), obs_above=float((fc["FAR"] > alpha + 1e-12).mean()),
                pred_above=float(fc["p_above"].mean()), n0=sorted(fc["n0"].unique()), m=sorted(fc["m"].unique()))


def far_section(models: dict) -> list:
    rows, rows2 = [], []
    for m in models.values():
        res = m["res"]
        alpha = m["conf"].get("alpha", 0.1)
        fs = far_summary(m)
        if fs is None:
            rows.append([m["short"], ms(res["FAR"]), f"{alpha:g}", "–", "–", "–", "–", "–"])
        else:
            rows.append([m["short"], ms(res["FAR"]), f"{alpha:g}", fmt(fs["exp"]), fmt(fs["sd"]), fmt(fs["z"], 2),
                         "yes" if not fs["z"] >= 1.645 else "**no**",
                         f"{100 * fs['obs_above']:.0f}% / {100 * fs['pred_above']:.0f}%"])
        far_cols = [c for c in res.columns if c.startswith("FAR_K")]
        groups = [f"FAR_{g}" for g in ("Indicator", "Supportive")]
        rows2.append([m["short"]] + [ms(res[c]) if c in res.columns else "–" for c in groups]
                     + [ms(res["miss_rate"]) if "miss_rate" in res.columns else "–",
                        "; ".join(f"{c[5:]} posts: {ms(res[c])}" for c in far_cols) or "–"])
    ns = [fs for fs in (far_summary(m) for m in models.values()) if fs]
    n_txt = (f" Here n₀ = {', '.join(str(v) for v in ns[0]['n0'])} not-at-risk calibration users and "
             f"m = {', '.join(str(v) for v in ns[0]['m'])} not-at-risk test users per fold.") if ns else ""
    return ["The conformal threshold bounds the *expected* false-alarm rate of a new not-at-risk user by α; single runs "
            "can exceed it. The guarantee check compares each model's FAR with what the guarantee predicts for this "
            "number of calibration and test users (see *Metric definitions*)." + n_txt, "",
            table(["Model", "FAR", "α", "Expected FAR under the guarantee", "Predicted SD per run", "z",
                   "Consistent with the guarantee", "Runs with FAR > α: observed / predicted"], rows), "",
            "False alarms by the label of the not-at-risk user (C-SSRS: Indicator or Supportive; on KDD 2023 every "
            "not-at-risk user is Indicator) and by timeline length (posts), and the miss rate (1 − recall):", "",
            table(["Model", "FAR Indicator", "FAR Supportive", "Miss rate", "FAR by timeline length"], rows2)]


def sfmt(v, d=3) -> str:
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "–"
    return f"{v:+.{d}f}" if np.isfinite(v) else "–"


def paired(a: pd.DataFrame, b: pd.DataFrame, met: str):
    """Fold means of a and b on their common folds, and the exact signed-rank p over paired runs and over folds."""
    fa, fb = a.groupby("fold")[met].mean(), b.groupby("fold")[met].mean()
    folds = sorted(set(fa.index) & set(fb.index))
    fa, fb = fa.loc[folds].to_numpy(float), fb.loc[folds].to_numpy(float)
    p_runs = float("nan")
    if a["seed"].nunique() > 1 and b["seed"].nunique() > 1:
        j = a[["fold", "seed", met]].merge(b[["fold", "seed", met]], on=["fold", "seed"], suffixes=("_a", "_b"))
        p_runs = signed_rank_exact(j[met + "_a"], j[met + "_b"])
    return fa, fb, p_runs, signed_rank_exact(fa, fb)


def synthetic_text(syn) -> str:
    if not syn:
        return "–"
    gain = f"AUROC gain {syn.get('auroc_gain', float('nan')):+.2f}"
    if syn.get("passed"):
        return f"passed ({gain})"
    return f"**missed** ({gain}" + ("" if syn.get("drift_ok", True) else "; V does not drift") + ")"


def ablation_section(models: dict) -> list:
    if REF not in models:
        return ["_No SNN results (`main_proposal`) yet: ablations skipped._"]
    abl = [t for t in ABLATIONS if t in models]
    if not abl:
        return ["_No ablation results yet._"]
    a = models[REF]["res"]
    rows = []
    for t in (REF,) + tuple(abl):
        m = models[t]
        res = m["res"]
        if has(res, "synops_per_post"):
            ops = f"{fmt(res['synops_per_post'].mean(), 0)} additions (measured)"
        elif has(res, "dense_equiv_macs_per_post"):
            ops = f"{fmt(res['dense_equiv_macs_per_post'].mean(), 0)} multiply-adds"
        else:
            ops = "–"
        rows.append(["**SNN**" if t == REF else m["short"],
                     "none (the method)" if t == REF else m["what"].replace("ablation: ", ""), len(res)]
                    + [ms(res[c], d) if c in res.columns else "–" for c, _, d in ABL_COLS]
                    + [ops, synthetic_text(m.get("synthetic"))])
    diff_rows = []
    for t in abl:
        b = models[t]["res"]
        cells = []
        for met, higher in ABL_DIFFS:
            if not (has(a, met) and has(b, met)):
                cells.append("–")
                continue
            fa, fb, p_runs, p_folds = paired(a, b, met)
            better = int(((fb > fa) if higher else (fb < fa)).sum())
            cells.append(f"{sfmt(np.nanmean(b[met]) - np.nanmean(a[met]), DEC.get(met, 3))} "
                         f"({better}/{len(fa)}; p {fmt(p_runs)} / {fmt(p_folds)})")
        diff_rows.append([models[t]["short"]] + cells)
    return ["Each ablation changes one thing in the SNN; data, folds, seeds, training settings and the threshold rule "
            "are the same. Test users, mean ± SD over runs.", "",
            table(["Model", "Change", "Runs"] + [n for _, n, _ in ABL_COLS]
                  + ["Ops / post beyond the input layer", "Synthetic check"], rows), "",
            "Paired differences, Δ = ablation − SNN (mean over runs). In brackets: folds where the ablation is better "
            "(higher F_lat and AUROC; lower ECE and posts to alarm) / folds; exact signed-rank p over the paired runs / "
            "over the fold means.", "",
            table(["Ablation"] + [f"Δ {NAMES.get(met, met)}" for met, _ in ABL_DIFFS], diff_rows)]


def training_section(models: dict) -> list:
    rows = []
    for m in models.values():
        res = m["res"]
        be = pd.to_numeric(res.get("best_epoch", pd.Series(dtype=float)), errors="coerce").dropna()
        ep = pd.to_numeric(res.get("epochs_run", pd.Series(dtype=float)), errors="coerce").dropna()
        extra = ""
        if "C" in res.columns:
            extra = "C chosen: " + ", ".join(f"{v:g}" for v in res["C"])
        rows.append([m["short"],
                     f"{be.mean():.1f} (range {be.min():g}–{be.max():g})" if len(be) else "–",
                     f"{int((be <= 2).sum())}/{len(be)}" if len(be) else "–",
                     f"{ep.mean():.1f}" if len(ep) else "–", ms(res.get("minutes", pd.Series(dtype=float)), 2),
                     extra])
    return [table(["Model", "Best epoch", "Runs with best epoch ≤ 2", "Epochs run", "Minutes / run", "Notes"], rows)]


def post_level_section(models: dict, data_dir: Path) -> list:
    pf, uf = data_dir / "posts.csv", data_dir / "users.csv"
    if not (pf.exists() and uf.exists()):
        return []
    posts = pd.read_csv(pf, usecols=lambda c: c in ("user_id", "post_idx", "post_at_risk"), dtype={"user_id": str})
    if "post_at_risk" not in posts.columns:
        return []
    users = pd.read_csv(uf, dtype={"user_id": str}).set_index("user_id")
    posts = posts.rename(columns={"post_idx": "k"})
    rows, curve_rows = [], []
    rel = list(range(-3, 4))
    for m in models.values():
        stats = {"V_all": [], "e_all": [], "V_risk": [], "e_risk": []}
        curves, neg_means = [], []
        for f in sorted(m["dir"].glob("fold*_seed*/test_posts.csv")):
            tp = pd.read_csv(f, dtype={"user_id": str}).merge(posts, on=["user_id", "k"], how="inner")
            if tp.empty:
                continue
            tp["user_at_risk"] = tp["user_id"].map(users["at_risk"])
            risk = tp[tp["user_at_risk"] == 1]
            for col in ("V", "e"):
                if col in tp.columns and tp[col].notna().any():
                    stats[f"{col}_all"].append(auroc(tp["post_at_risk"], tp[col]))
                    stats[f"{col}_risk"].append(auroc(risk["post_at_risk"], risk[col]))
            if "p_ts" in tp.columns:
                tp["rel"] = tp["k"] - tp["user_id"].map(users["onset_post"])
                curves.append(tp[tp["rel"].between(rel[0], rel[-1])].groupby("rel")["p_ts"].mean().reindex(rel))
                neg_means.append(tp.loc[tp["user_at_risk"] == 0, "p_ts"].mean())
        if any(stats.values()):
            rows.append([m["short"], ms(stats["V_all"]), ms(stats["e_all"]), ms(stats["V_risk"]), ms(stats["e_risk"])])
        if curves:
            c = pd.concat(curves, axis=1).mean(axis=1)
            curve_rows.append([m["short"]] + [fmt(c.get(r), 3) for r in rel] + [fmt(np.nanmean(neg_means), 3)])
    if not rows:
        return []
    return ["Does the score single out the posts that are themselves labelled at risk? AUROC of the per-post score "
            "against the post's own label (mean ± SD over runs).", "",
            table(["Model", "V_k, all test posts", "e_k, all test posts", "V_k, within at-risk users",
                   "e_k, within at-risk users"], rows), "",
            "Mean temperature-scaled risk $\\hat p_k$ at posts relative to the onset (0 = first at-risk post), at-risk "
            "test users; last column: mean over all posts of users never at risk.", "",
            table(["Model"] + [f"{r:+d}" if r else "0 (onset)" for r in rel] + ["Never at risk"], curve_rows)]


def tuning_section(runs_dir: Path, prefix: str) -> list:
    out = []
    for f in sorted(runs_dir.glob("tuning_*.csv")):
        if bool(prefix) != f.stem.startswith("tuning_smoke"):
            continue
        t = pd.read_csv(f)
        g = t.groupby("candidate")
        rows = [[c, ms(d["val_lsel"]), ms(d["val_auroc_last"]), ms(d["val_auroc_post1"]), ms(d["best_epoch"], 1)]
                for c, d in g]
        out += [f"`{f.name}` (validation users only; lower LSEL is better, 0.693 = always V = 0):", "",
                table(["Candidate", "Val LSEL", "Val AUROC (last post)", "Val AUROC (post 1)", "Best epoch"], rows), ""]
    return out


def key_numbers(models: dict, ds_key: str) -> list:
    out = []
    if REF in models:
        r = models[REF]["res"]
        alpha = models[REF]["conf"].get("alpha", 0.1)
        out.append(f"- **SNN:** F_lat {ms(r['Flat'])}, AUROC (all posts) {ms(r['auroc_all'])}, AUROC after 1 post "
                   f"{ms(r['auroc_at1_carry'])}, FAR {ms(r['FAR'])} (α = {alpha:g}), median posts to alarm "
                   f"{ms(r['median_posts_to_alarm'], 1)}, ECE (τ) {ms(r['ECE_p_ts'])}.")
        if has(r, "Flat_onset"):
            out.append(f"- **SNN relative to onset:** F_lat (onset) {ms(r['Flat_onset'])}; flagged by onset "
                       f"{ms(r['recall_by_onset'])}; flagged before onset {ms(r['recall_before_onset'])}; median lead "
                       f"{ms(r['median_lead_posts'], 1)} posts / {ms(r.get('median_lead_days', np.nan), 1)} days.")
        fs = far_summary(models[REF])
        if fs:
            out.append(f"- **α guarantee (SNN):** observed FAR {fmt(np.nanmean(r['FAR']))}; expected under the "
                       f"guarantee {fmt(fs['exp'])} (predicted SD per run {fmt(fs['sd'])}); z = {fmt(fs['z'], 2)}: "
                       + ("consistent with the guarantee." if not fs["z"] >= 1.645
                          else "**above what the guarantee allows**."))
        abl = [t for t in ABLATIONS if t in models and has(models[t]["res"], "Flat")]
        if abl:
            parts = []
            for t in abl:
                fa, fb, _, p_folds = paired(r, models[t]["res"], "Flat")
                parts.append(f"{models[t]['short']} {sfmt(np.nanmean(models[t]['res']['Flat']) - np.nanmean(r['Flat']))}"
                             f" (SNN better in {int((fa > fb).sum())}/{len(fa)} folds)")
            out.append("- **Ablations, F_lat minus the SNN's:** " + "; ".join(parts) + ".")
    main = core(models)
    ranked = sorted(((np.nanmean(m["res"]["Flat"]), m["short"]) for m in main.values() if has(m["res"], "Flat")),
                    reverse=True)
    if ranked:
        out.append("- **F_lat ranking:** " + " > ".join(f"{s} {v:.3f}" for v, s in ranked) + ".")
    ranked = sorted(((np.nanmean(m["res"]["auroc_all"]), m["short"]) for m in main.values()
                     if has(m["res"], "auroc_all")), reverse=True)
    if ranked:
        out.append("- **AUROC (all posts) ranking:** " + " > ".join(f"{s} {v:.3f}" for v, s in ranked) + ".")
    return out


# ----------------------------------------------------------------------------------------------------------------------
def shown_path(path: Path) -> str:
    """A path relative to the current folder when it lies inside it (no user names in the report), else absolute."""
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve())) or "."
    except ValueError:
        return str(path)


def build(root: Path, out_root: Path, out: Path, smoke: bool, figures: bool) -> str:
    prefix = "smoke_" if smoke else ""
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    L = [f"# Results report{' (SMOKE TEST: tiny encoder, subset, 3 epochs; numbers are meaningless)' if smoke else ''}",
         "",
         f"Generated {now} by `scripts/build_report.py` from the saved runs; do not edit by hand (every notebook "
         f"rebuilds it in its last cell). Data from `{shown_path(root)}`, runs from `{shown_path(out_root)}`. Deviations from the proposal and "
         f"every use of the test set are in `CHANGES_FROM_PROPOSAL.md`.", ""]
    all_models, warn = {}, []
    for ds in DATASETS:
        all_models[ds["key"]] = load_models(out_root / ds["runs"], prefix)

    # ---- overview across datasets ----
    present = [ds for ds in DATASETS if all_models[ds["key"]]]
    L += ["## Overview", ""]
    if not present:
        L += ["_No finished runs found yet._", ""]
    else:
        tags = [t for t, *_ in MODELS] + sorted({t for ds in present for t in all_models[ds["key"]]}
                                                - {t for t, *_ in MODELS})
        rows = []
        for t in tags:
            cells, any_ = [], False
            for ds in present:
                m = all_models[ds["key"]].get(t)
                if m is None:
                    cells += ["–"] * 3
                else:
                    any_ = True
                    cells += [ms(m["res"]["Flat"]), ms(m["res"]["auroc_all"]), ms(m["res"]["FAR"])]
            if any_:
                short = next((m["short"] for ds in present for k, m in all_models[ds["key"]].items() if k == t), t)
                rows.append([short] + cells)
        header = ["Model"] + [f"{h} ({ds['key']})" for ds in present for h in ("F_lat", "AUROC", "FAR")]
        L += ["Test users, mean ± SD over runs.", "", table(header, rows), ""]
        shown = {t for ds in present for t in all_models[ds["key"]]}   # list only models that have results
        L += ["Models: " + "; ".join(f"**{s}** = {w}" for t, s, w, *_ in MODELS if t in shown) + ".", ""]

    # ---- per dataset ----
    for ds in DATASETS:
        models = all_models[ds["key"]]
        data_dir, runs_dir = root / ds["data"], out_root / ds["runs"]
        L += [f"## {ds['title']}", "", f"Data `{ds['data']}/`, runs `{ds['runs']}/`.", ""]
        L += ["### Data", ""] + data_section(ds, data_dir) + [""]
        if not models:
            L += ["_No finished runs for this dataset yet._", ""]
            continue
        no_preds = [m["short"] for m in models.values() if not any(m["dir"].glob("fold*_seed*/test_users.csv"))]
        if no_preds:
            why = (" KDD 2023 is used under an IRB-governed data agreement that does not allow sharing them (README, "
                   "Data), so they are kept outside the repository." if ds["key"] == "kdd2023" else "")
            L += [f"_The per-user and per-post test predictions (`test_users.csv`, `test_posts.csv`) of "
                  f"{len(no_preds)} of {len(models)} models are not available here.{why} The parts that need them "
                  "(the check against the α guarantee, the post-level analysis, and the figures of recall by "
                  "timeline length, score growth, reliability and the onset curve) are empty or left out; every other "
                  "number comes from each run's `results.csv` and is unchanged._", ""]
            warn.append(f"{ds['key']}: no per-user test predictions for {', '.join(no_preds)}; the parts that need "
                        "them are left out.")
        missing = [s for t, s, _, role, _ in MODELS if t not in models and role in ("method", "ablation", "baseline")
                   and not (t == "A8_timeleak" and ds["key"] == "cssrs")]   # A8 needs timestamps
        if missing:
            warn.append(f"{ds['key']}: no results yet for {', '.join(missing)}.")
        for m in models.values():
            n, exp = len(m["res"]), expected_runs(m)
            if n < exp:
                warn.append(f"{ds['key']}: {m['short']} has {n} of {exp} runs (`{m['folder']}/results.csv`).")
        main = core(models)   # the main tables; A2-A6 are in the ablation section
        L += ["### Key numbers", ""] + key_numbers(models, ds["key"]) + [""]
        L += ["### Runs", ""] + runs_section(models) + [""]
        L += ["### Setup", ""] + setup_section(models) + [""]
        L += ["### Main results (test users, mean ± SD over runs)", "", models_table(main, MAIN_COLS), ""]
        if any(has(m["res"], "Flat_onset") for m in main.values()):
            L += ["### Earliness relative to the onset of risk", "", models_table(main, ONSET_COLS), ""]
        if any(has(m["res"], "recall_Ideation") for m in main.values()):
            L += ["### Recall by risk level (users' most severe label)", "", models_table(main, LEVEL_COLS), ""]
        L += ["### Proposal's hypothesis rule", ""] + rule_section(main) + [""]
        L += ["### Paired comparisons with the SNN", ""] + compare_section(main) + [""]
        L += ["### Ablations of the SNN (one change each)", ""] + ablation_section(models) + [""]
        L += ["### False alarms and the α guarantee", ""] + far_section(models) + [""]
        L += ["### Calibration", "", models_table(main, CAL_COLS), ""]
        snn_like = {k: v for k, v in models.items() if has(v["res"], "gamma")}
        if snn_like:
            L += ["### Spiking activity, cost and leaks", "", models_table(snn_like, SPIKE_COLS), ""]
        L += ["### Training behaviour", ""] + training_section(models) + [""]
        L += ["### Robustness: short timelines and post order (A7)", "",
              "Reversed/shuffled: the same model reads every calibration and test timeline in another order (threshold "
              "recomputed). Small changes mean the score adds up evidence rather than using the order.", "",
              models_table(main, [c for c in ROBUST_COLS if any(has(m["res"], c[0]) for m in main.values())]), ""]
        pl = post_level_section(main, data_dir)
        if pl:
            L += ["### Post-level analysis", ""] + pl + [""]
        tu = tuning_section(runs_dir, prefix)
        if tu:
            L += ["### Validation-only tuning", ""] + tu
        if figures:
            try:
                sys.path.insert(0, str(Path(__file__).resolve().parent))
                import make_figures
                fig_dir = out_root / ("figures_smoke" if smoke else "figures") / ds["key"]
                make_figures.ERRORS.clear()
                made = make_figures.make_all(root, out_root, fig_dir, ds["key"], prefix)
                warn += list(make_figures.ERRORS)
                if made:
                    L += ["### Figures", ""]
                    for p in made:
                        rel = os.path.relpath(p, out.parent)
                        L += [f"![{p.stem}]({rel})  ", f"`{rel}` (PDF next to it)", ""]
            except Exception as err:  # figures must never block the report
                warn.append(f"{ds['key']}: figures not made ({type(err).__name__}: {err}).")

    L += ["## Metric definitions", "", GLOSSARY, ""]
    L += ["## Notes and warnings", ""] + ([f"- {w}" for w in warn] or ["- None."]) + [""]
    L += ["## Provenance", "",
          f"- Report built with Python {platform.python_version()}, pandas {pd.__version__}, on {platform.platform()}.",
          "- Per-run configuration (incl. PyTorch version and device) is in each run's `config.json`; per-user and "
          "per-post test predictions in `test_users.csv` and `test_posts.csv` (for KDD 2023 these are kept outside "
          "the repository: IRB-governed data, see README).",
          "- Regenerate: `python3 scripts/build_report.py` (add `--smoke` for smoke-test runs)."]
    text = "\n".join(L) + "\n"
    out.write_text(text, encoding="utf-8")
    n = sum(len(v) for v in all_models.values())
    print(f"report written to {out}: {n} model results across "
          f"{', '.join(ds['key'] for ds in present) or 'no datasets'}" + (f"; {len(warn)} warning(s)" if warn else ""))
    return text


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path("."), help="folder with data_kdd2023/ and data/")
    ap.add_argument("--out-root", type=Path, default=None, help="folder with runs_kdd2023/ and runs/ (default: root)")
    ap.add_argument("--out", type=Path, default=None, help="report file (default: <out-root>/report.md)")
    ap.add_argument("--smoke", action="store_true", help="report the smoke-test runs (run tags smoke_*)")
    ap.add_argument("--no-figures", action="store_true")
    a = ap.parse_args()
    root = a.root.resolve()
    out_root = (a.out_root or a.root).resolve()
    out = (a.out or out_root / ("report_smoke.md" if a.smoke else "report.md")).resolve()
    if a.out is None and not a.smoke:
        missing = [ds["data"] for ds in DATASETS
                   if (out_root / ds["runs"]).is_dir() and not (root / ds["data"] / "users.csv").exists()]
        if missing:
            # A fresh clone has the saved runs but no data: the data tables, the post-level analysis and two figures
            # need them. Keep the complete report.md and write the rest next to it (every table in it is the same).
            out = out_root / "report_without_data.md"
            print(f"no prepared data in {', '.join(missing)} (see README, Data): writing {out.name}, which lacks the "
                  "data tables, the post-level analysis, some figures and, for KDD 2023, the parts that need the "
                  "per-user predictions; report.md is left as it is")
    build(root, out_root, out, a.smoke, not a.no_figures)
