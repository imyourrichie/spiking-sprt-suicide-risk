# Spiking SPRT: recurrent spiking networks as learned sequential tests for early, calibrated suicide-risk alerts

CIS 6930 Generative AI (graduate), University of South Florida, Fall 2026 · Phong Tran

A screening model that reads a Reddit user's posts one at a time must decide after every post whether to raise an
alarm. This project trains a **recurrent spiking neural network (SNN)** whose output neuron's membrane potential
$V_k$ estimates the **log-likelihood ratio** of the posts read so far (a learned sequential probability ratio test,
SPRT), and sets the alarm threshold with **conformal risk control**, so the false-alarm rate on users who are not at
risk is guaranteed to be at most α = 0.10 in expectation.

**Research question.** Does a recurrent SNN whose output potential is trained to track the log-likelihood ratio raise
earlier and better-calibrated suicide-risk alarms than a non-spiking sequential test (SPRT-TANDEM) and an
architecture-matched non-spiking twin, at the same guaranteed false-alarm rate?

**Answer: no (a negative result), on both datasets.** The SNN keeps the false-alarm guarantee and beats SPRT-TANDEM
with the authors' default settings on early detection in every fold, but it does not beat the "oblivious"
SPRT-TANDEM or its non-spiking twin by more than one standard deviation, and its raw probabilities are worse calibrated.
It matches the twin's detection with about 7–8× fewer operations per post. The ablations show which parts matter
(depth, the number of time steps per post, the output leak) and which do not (recurrence, the domain-specific
encoder). Full analysis: [`report.md`](report.md) and the paper draft in [`paper/`](paper/).

| Test users, mean ± SD over 15 runs (B1: 5) | F_lat KDD 2023 | AUROC KDD 2023 | FAR KDD 2023 | F_lat C-SSRS | AUROC C-SSRS | FAR C-SSRS |
|---|---|---|---|---|---|---|
| **SNN (the method)** | 0.299 ± 0.096 | 0.692 ± 0.058 | 0.108 ± 0.069 | 0.394 ± 0.160 | 0.766 ± 0.046 | 0.074 ± 0.064 |
| A1: non-spiking twin | 0.272 ± 0.093 | 0.675 ± 0.053 | 0.091 ± 0.039 | 0.339 ± 0.143 | 0.757 ± 0.056 | 0.077 ± 0.049 |
| B1: logistic regression, running mean | 0.374 ± 0.089 | 0.703 ± 0.045 | 0.069 ± 0.045 | 0.575 ± 0.071 | 0.775 ± 0.048 | 0.091 ± 0.141 |
| B2: SPRT-TANDEM, authors' defaults | 0.199 ± 0.062 | 0.710 ± 0.024 | 0.103 ± 0.057 | 0.114 ± 0.092 | 0.748 ± 0.046 | 0.051 ± 0.027 |
| B2: SPRT-TANDEM, oblivious | 0.328 ± 0.046 | 0.707 ± 0.050 | 0.081 ± 0.060 | 0.407 ± 0.141 | 0.774 ± 0.047 | 0.077 ± 0.059 |
| B3: same SNN, last-post cross-entropy | 0.320 ± 0.080 | 0.705 ± 0.051 | 0.075 ± 0.036 | 0.340 ± 0.160 | 0.753 ± 0.051 | 0.077 ± 0.077 |

F_lat: eRisk's latency-weighted F1 (higher is better). FAR: share of not-at-risk test users ever flagged (target
α = 0.10). Every number in this README, in `report.md` and in the paper is computed from the saved runs in `runs*/`.

## Repository layout

```
snn_spiking_sprt.ipynb          the method (Spiking SPRT) and all its ablations (SNN_VARIANT=A1, A2_1layer, ..., A8)
b1_logreg_baseline.ipynb        B1: logistic regression on the running mean of the post vectors
b2_sprt_tandem.ipynb            B2: SPRT-TANDEM (authors' code at b97a011, adapted; B2_VARIANT=oblivious|default)
b3_snn_full_timeline_ce.ipynb   B3: the same SNN trained with cross-entropy on the last post only
scripts/
  run_all.sh                    run every notebook for one dataset in order, then rebuild report.md
  smoke_test.sh                 the whole pipeline on made-up data in about a minute (no dataset needed)
  make_synthetic_data.py        the made-up data for the smoke test (KDD 2023 file format)
  download_data.sh              download C-SSRS, prepare both datasets
  prepare_data.py               Reddit C-SSRS  -> data/posts.csv, data/users.csv (fixed splits)
  prepare_kdd.py                KDD 2023       -> data_kdd2023/posts.csv, users.csv, stats.json
  build_report.py               all saved runs -> report.md (tables, statistics) and figures/ (via make_figures.py)
  make_figures.py               the figures in figures/<dataset>/
  make_paper_tables.py          the LaTeX tables of the paper (paper/tables/) from the saved runs
data/README.md                  C-SSRS: source, columns, known issues (the data itself is not in the repository)
data_kdd2023/                   KDD 2023: README.md and stats.json (the data itself is not in the repository)
runs/, runs_kdd2023/            saved results of every run: config.json, history.csv, metrics.json, per-user and
                                per-post test predictions; summary.csv/results.csv per model (checkpoints omitted)
figures/                        generated figures (PNG and PDF) per dataset
report.md                       generated results report: every table, statistic and figure
paper/                          the report (LaTeX, compiles on Overleaf)
CHANGES_FROM_PROPOSAL.md        every deviation from Proposal.pdf, every use of the test set, dated change log
CONTRIBUTIONS.md                what comes from where, and what I changed
Proposal.pdf                    the approved proposal
```

Configuration is separated from logic: each notebook starts with one configuration cell (a `Config` dataclass, the
training presets and the variant table), and every setting used by the scripts is an environment variable
(table below). Results are never written into the notebooks; every run writes its own folder.

## Install

Python 3.13 (tested with 3.13.0). A CPU is enough: the SNN trains in seconds per run, and is slower on a GPU.

```bash
git clone <this repository> && cd <repository>
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

The real runs use the frozen encoder [`mental/mental-roberta-base`](https://huggingface.co/mental/mental-roberta-base),
which is gated on Hugging Face: request access on its page, then log in once with `hf auth login`. The smoke test
and the report rebuild below need neither the encoder nor the data.

## Quick start

**1. Smoke test (about 1–2 minutes on a CPU, no data needed).**

```bash
scripts/smoke_test.sh
```

It writes made-up users in the KDD 2023 file format, prepares them with the same code as the real data, runs the
SNN, the A1 and A8 ablations and the baselines B1–B3 (tiny random encoder, small subset, 3 epochs, one fold), and
writes `smoke_out/report_smoke.md` with figures. The notebooks' built-in checks (surrogate gradient, output
recursion, padding invariance, memory across posts, loss formula, conformal rule, latency penalty) run as in a full
run. The numbers are meaningless; the test checks that everything runs.

**2. Rebuild the report, figures and paper tables from the saved runs (seconds).**

```bash
python3 scripts/build_report.py          # report.md and figures/<dataset>/
python3 scripts/make_paper_tables.py     # paper/tables/*.tex, and the figures copied to paper/figures/
```

In a fresh clone (saved runs, no data) `build_report.py` writes `report_without_data.md` and leaves `report.md`
alone: it has every table of `report.md` except the data description, the post-level analysis and two figures
(recall by timeline length, the onset curve), which need the prepared data; every table it does have is identical to
the one in `report.md`, and the figures it rewrites are byte-identical.

**3. Reproduce the headline results (needs the data and MentalRoBERTa access).**

```bash
scripts/download_data.sh                 # C-SSRS from Zenodo; KDD 2023 must be requested (see Data)
scripts/run_all.sh  > ~/run_kdd2023.log 2>&1          # KDD 2023: every model and ablation, then report.md
scripts/run_all.sh cssrs > ~/run_cssrs.log 2>&1       # Reddit C-SSRS
```

One dataset takes about 30 minutes on a laptop CPU (Apple M3), most of it encoding the posts once per encoder;
each training run takes a few seconds. Run a subset with `ONLY="snn B2_oblivious"` or resume with
`FROM=A1`. One notebook alone:
`SNN_DATASET=kdd2023 SNN_VARIANT=main jupyter nbconvert --to notebook --execute snn_spiking_sprt.ipynb --output-dir executed/kdd2023`.

## Data

The repository contains **no data**: no post text, no user names. `runs*/` hold model outputs for pseudonymous user
ids (`kdd-0000`, `user-0`, ...) only.

| | Reddit C-SSRS (Gaur et al., WWW 2019) | KDD 2023 (Lee et al., KDD 2023) |
|---|---|---|
| Content | 500 users, 9,127 posts from 15 mental-health subreddits; 5 user-level C-SSRS labels by psychiatrists | 818 users, 7,506 posts (7,592 rows before de-duplication) from bipolar subreddits and r/SuicideWatch; a C-SSRS label and a timestamp on every post |
| Access | Public: Zenodo [10.5281/zenodo.2667859](https://doi.org/10.5281/zenodo.2667859), CC BY 4.0. `scripts/download_data.sh` downloads it | From the authors on request: [dataset page](https://sites.google.com/view/daeun-lee/dataset/kdd-2023). Put `2301292000_bf_sliding.json` in `KDD2023_dataset/` |
| File and SHA-256 | `500_Reddit_users_posts_labels.csv`, `7be0336b…7d765b24` | `2301292000_bf_sliding.json`, `d6a5e1d9…5ca4dd5b` |
| Prepared by | `scripts/prepare_data.py` → `data/` | `scripts/prepare_kdd.py` → `data_kdd2023/` |
| Details | [`data/README.md`](data/README.md) | [`data_kdd2023/README.md`](data_kdd2023/README.md) |

Both preparation scripts are deterministic (standard library only) and fix the cross-validation splits once (seed
2026): 5 label-stratified folds of test users; the other users of each fold are split 60/20/20 into fit (training),
validation (early stopping, temperature, every choice) and calibration (the alarm threshold) users. Users, never
posts, are split, and the embedding normalization uses fit users only, so there is no leakage between the roles.

## Models and run tags

Each configuration writes `runs_kdd2023/<tag>/` (KDD 2023) or `runs/<tag>/` (C-SSRS), one sub-folder per fold and seed.

| Step in `run_all.sh` | Run tag | What changes | How it is run |
|---|---|---|---|
| `snn` | `main_proposal` | the method | `snn_spiking_sprt.ipynb` |
| `A1` | `A1_nonspiking` | sigmoid units instead of spikes | `SNN_VARIANT=A1` |
| `A2_1layer` / `A2_norec` | `A2_1layer` / `A2_norec` | one LIF layer / no recurrence (R = 0) | `SNN_VARIANT=A2_1layer` / `A2_norec` |
| `A3_T1` / `A3_T8` | `A3_T1` / `A3_T8` | 1 / 8 time steps per post instead of 4 | `SNN_VARIANT=A3_T1` / `A3_T8` |
| `A4` | `A4_gamma1` | output leak γ = 1 (no forgetting) | `SNN_VARIANT=A4` |
| `A6` | `A6_robertabase` | roberta-base instead of MentalRoBERTa | `SNN_VARIANT=A6` |
| `A8` | `A8_timeleak` | output leak per day instead of per post (KDD 2023 only) | `SNN_VARIANT=A8` |
| `B1` | `b1_logreg` | logistic regression on the running mean | `b1_logreg_baseline.ipynb` |
| `B2_oblivious` / `B2_default` | `B2_sprt_tandem_oblivious` / `B2_sprt_tandem` | SPRT-TANDEM | `b2_sprt_tandem.ipynb`, `B2_VARIANT=` |
| `B3` | `B3_final_ce_proposal` | last-post cross-entropy | `b3_snn_full_timeline_ce.ipynb` |

A5 (the readout) is reported inside every run (raw and temperature-scaled probabilities); A7 (post order reversed
and shuffled) runs inside every protocol run. On C-SSRS, `runs/main` is the first SNN run on the raw text (v1),
kept for the record (see `CHANGES_FROM_PROPOSAL.md`, section 6).

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `SNN_DATASET` | `kdd2023` | `kdd2023` or `cssrs` (set by `run_all.sh` from its argument) |
| `SNN_VARIANT` | `main` | the method or one ablation (table above) |
| `SNN_PRESET` | `proposal` | training settings: `proposal` or `regularized` |
| `B2_VARIANT` | `oblivious` | SPRT-TANDEM score: `oblivious` or `default` (TANDEM formula) |
| `SNN_SMOKE` | `0` | `1` = smoke-test settings (tiny encoder, subset, 3 epochs, one fold; run tags `smoke_*`) |
| `SNN_RESUME` | `0` | `1` = reuse finished runs with the same configuration |
| `SNN_ROOT`, `SNN_OUT` | project folder | where the data are read / where cache, runs, executed notebooks and the report go |
| `PYTHON`, `KERNEL` | `python3` | Python and Jupyter kernel used by the scripts |
| `ONLY`, `FROM` | all steps | `run_all.sh`: run only some steps, or start at one |

All model and training settings (h = 128, 2 LIF layers, T = 4, η = 0.1, Adam 10⁻³, batch 16, ≤ 100 epochs,
patience 10, α = 0.10, 5 folds × 3 seeds) are in the `Config` dataclass of each notebook.

## Reproducibility

* **Seeds.** Every run is one (fold, seed) pair with seeds 0, 1, 2 (B1 is deterministic: seed 0). `set_seed` seeds
  Python, NumPy and PyTorch; the seed, fold and full configuration are saved in each run's `config.json`.
* **Logged with every run** (`config.json`): the configuration, fold, seed, user counts per role, device, PyTorch
  version, GPU (if any) and, for runs made from this repository, the git commit and whether tracked files had
  uncommitted changes, plus Python version, OS and CPU. Per-epoch losses are in `history.csv`; all metrics in
  `metrics.json`; per-user and per-post test predictions in `test_users.csv` and `test_posts.csv`.
* **Hardware.** Every reported result was computed on a CPU (Apple M3, 8 cores, 16 GB, macOS 26), PyTorch 2.14.0.
* **Determinism.** On one machine and PyTorch version the runs are deterministic (a re-run of the C-SSRS SNN
  reproduced F_lat 0.394 and AUROC 0.766 exactly). Across PyTorch versions results differ by up to about 0.01.
* **Test set.** Every evaluation on test users is logged in `CHANGES_FROM_PROPOSAL.md` (section 8, runs 1–29); all
  choices were made on validation users.

## History and provenance

The work started on 2026-11-09 (data review) and is documented day by day in the change log at the end of
[`CHANGES_FROM_PROPOSAL.md`](CHANGES_FROM_PROPOSAL.md), which also records which run produced each number. The
project was put under version control on 2026-12-10; the commits from then on show the final clean-up, the
repository files and the paper. Base code: SPRT-TANDEM-PyTorch at commit `b97a011` (see
[`CONTRIBUTIONS.md`](CONTRIBUTIONS.md)).

## AI tool declaration

I used Claude (Anthropic) as a coding assistant to implement, test and debug the notebooks and scripts, to check
papers and code, and to draft documentation and parts of the report. The research question, the method design, the
experimental design and the choice of ablations are mine; every reported number was produced by the code in this
repository.
