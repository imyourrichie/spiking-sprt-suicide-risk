# Results report

Generated 2026-12-10 20:07 by `scripts/build_report.py` from the saved runs; do not edit by hand (every notebook rebuilds it in its last cell). Data from `.`, runs from `.`. Deviations from the proposal and every use of the test set are in `CHANGES_FROM_PROPOSAL.md`.

## Overview

Test users, mean ± SD over runs.

| Model | F_lat (kdd2023) | AUROC (kdd2023) | FAR (kdd2023) | F_lat (cssrs) | AUROC (cssrs) | FAR (cssrs) |
|---|---|---|---|---|---|---|
| SNN | 0.299 ± 0.096 | 0.692 ± 0.058 | 0.108 ± 0.069 | 0.394 ± 0.160 | 0.766 ± 0.046 | 0.074 ± 0.064 |
| SNN-v1 | – | – | – | 0.401 ± 0.157 | 0.762 ± 0.048 | 0.074 ± 0.062 |
| A1 | 0.272 ± 0.093 | 0.675 ± 0.053 | 0.091 ± 0.039 | 0.339 ± 0.143 | 0.757 ± 0.056 | 0.077 ± 0.049 |
| A8 | 0.276 ± 0.096 | 0.674 ± 0.055 | 0.090 ± 0.045 | – | – | – |
| A2 (1 layer) | 0.242 ± 0.088 | 0.673 ± 0.054 | 0.063 ± 0.043 | 0.259 ± 0.127 | 0.715 ± 0.050 | 0.072 ± 0.058 |
| A2 (no R) | 0.318 ± 0.070 | 0.689 ± 0.057 | 0.070 ± 0.041 | 0.388 ± 0.155 | 0.756 ± 0.053 | 0.067 ± 0.060 |
| A3 (T=1) | 0.250 ± 0.079 | 0.659 ± 0.051 | 0.092 ± 0.064 | 0.361 ± 0.151 | 0.743 ± 0.050 | 0.077 ± 0.052 |
| A3 (T=8) | 0.311 ± 0.108 | 0.685 ± 0.049 | 0.088 ± 0.049 | 0.336 ± 0.171 | 0.745 ± 0.051 | 0.071 ± 0.060 |
| A4 (γ=1) | 0.258 ± 0.089 | 0.677 ± 0.048 | 0.087 ± 0.043 | 0.319 ± 0.228 | 0.759 ± 0.058 | 0.083 ± 0.065 |
| A6 (roberta-base) | 0.277 ± 0.052 | 0.676 ± 0.041 | 0.081 ± 0.045 | 0.385 ± 0.170 | 0.756 ± 0.043 | 0.072 ± 0.052 |
| B1 | 0.374 ± 0.089 | 0.703 ± 0.045 | 0.069 ± 0.045 | 0.575 ± 0.071 | 0.775 ± 0.048 | 0.091 ± 0.141 |
| B2 | 0.199 ± 0.062 | 0.710 ± 0.024 | 0.103 ± 0.057 | 0.114 ± 0.092 | 0.748 ± 0.046 | 0.051 ± 0.027 |
| B2-obl | 0.328 ± 0.046 | 0.707 ± 0.050 | 0.081 ± 0.060 | 0.407 ± 0.141 | 0.774 ± 0.047 | 0.077 ± 0.059 |
| B3 | 0.320 ± 0.080 | 0.705 ± 0.051 | 0.075 ± 0.036 | 0.340 ± 0.160 | 0.753 ± 0.051 | 0.077 ± 0.077 |

Models: **SNN** = Spiking SPRT, proposal settings (the method); **SNN-v1** = Spiking SPRT v1: proposal settings on the raw C-SSRS text (before the v2 text repair); **A1** = ablation: non-spiking twin (sigmoid units instead of spikes); **A8** = ablation: time-aware output leak, γ per median gap instead of per post; **A2 (1 layer)** = ablation: one LIF layer instead of two; **A2 (no R)** = ablation: no recurrence (R_l = 0); **A3 (T=1)** = ablation: 1 time step per post instead of 4; **A3 (T=8)** = ablation: 8 time steps per post instead of 4; **A4 (γ=1)** = ablation: output leak γ = 1 (no forgetting); **A6 (roberta-base)** = ablation: roberta-base encoder instead of MentalRoBERTa; **B1** = baseline: logistic regression on the running mean of post vectors; **B2** = baseline: SPRT-TANDEM, TANDEM formula (authors' code); **B2-obl** = baseline: SPRT-TANDEM, oblivious formula (authors' code); **B3** = baseline: the same SNN trained with cross-entropy on the last post only.

## KDD 2023: bipolar / suicide-risk Reddit timelines (timestamps, post-level labels)

Data `data_kdd2023/`, runs `runs_kdd2023/`.

### Data

|  |  |
|---|---|
| Users / posts | 818 / 7,506 |
| At risk (users) | 543 (66.4%) |
| User labels | Ideation 331, Indicator 275, Behavior 133, Attempt 79 |
| Posts per user | median 7 (IQR 4–12), max 30; 130 users with ≤ 3 posts, 5 with 1 |
| Words per post | median 118, 90th percentile 353.5 |
| Post labels | Indicator 6223, Ideation 915, Behavior 263, Attempt 105 |
| Onset (first at-risk post) | median post 3; at post 1 for 180 of 543 at-risk users (33%) |
| At-risk posts per at-risk user | median 2 |
| Timeline span | median 283 days |
| Gap between a user's posts | median of user medians 18.2 days |
| Splits (fold 0) | fit 393, val 131, cal 130, test 164; not-at-risk calibration users n0 per fold: [44, 44, 44, 44, 44] |
| Cleaning | 7,592 source rows; 86 duplicate rows dropped (5 with conflicting labels: the more severe kept); posts 2010-03-06 to 2020-12-31 |

Details and known issues: `data_kdd2023/README.md`.

### Key numbers

- **SNN:** F_lat 0.299 ± 0.096, AUROC (all posts) 0.692 ± 0.058, AUROC after 1 post 0.567 ± 0.015, FAR 0.108 ± 0.069 (α = 0.1), median posts to alarm 5.2 ± 1.8, ECE (τ) 0.094 ± 0.025.
- **SNN relative to onset:** F_lat (onset) 0.368 ± 0.104; flagged by onset 0.069 ± 0.040; flagged before onset 0.051 ± 0.033; median lead -2.3 ± 1.4 posts / -58.1 ± 37.9 days.
- **α guarantee (SNN):** observed FAR 0.108; expected under the guarantee 0.089 (predicted SD per run 0.057); z = 0.75: consistent with the guarantee.
- **Ablations, F_lat minus the SNN's:** A1 -0.027 (SNN better in 3/5 folds); A2 (1 layer) -0.057 (SNN better in 3/5 folds); A2 (no R) +0.019 (SNN better in 2/5 folds); A3 (T=1) -0.049 (SNN better in 4/5 folds); A3 (T=8) +0.012 (SNN better in 3/5 folds); A4 (γ=1) -0.042 (SNN better in 3/5 folds); A6 (roberta-base) -0.022 (SNN better in 3/5 folds); A8 -0.023 (SNN better in 3/5 folds).
- **F_lat ranking:** B1 0.374 > B2-obl 0.328 > B3 0.320 > SNN 0.299 > A8 0.276 > A1 0.272 > B2 0.199.
- **AUROC (all posts) ranking:** B2 0.710 > B2-obl 0.707 > B3 0.705 > B1 0.703 > SNN 0.692 > A1 0.675 > A8 0.674.

### Runs

| Model | Folder | What | Runs | Encoder | PyTorch | Updated | Notebook |
|---|---|---|---|---|---|---|---|
| SNN | `main_proposal` | Spiking SPRT, proposal settings (the method) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:17 | snn_spiking_sprt.ipynb |
| A1 | `A1_nonspiking` | ablation: non-spiking twin (sigmoid units instead of spikes) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:49 | snn_spiking_sprt.ipynb with SNN_VARIANT=A1 |
| A8 | `A8_timeleak` | ablation: time-aware output leak, γ per median gap instead of per post | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:50 | snn_spiking_sprt.ipynb with SNN_VARIANT=A8 |
| A2 (1 layer) | `A2_1layer` | ablation: one LIF layer instead of two | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:15 | snn_spiking_sprt.ipynb with SNN_VARIANT=A2_1layer |
| A2 (no R) | `A2_norec` | ablation: no recurrence (R_l = 0) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:16 | snn_spiking_sprt.ipynb with SNN_VARIANT=A2_norec |
| A3 (T=1) | `A3_T1` | ablation: 1 time step per post instead of 4 | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:16 | snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T1 |
| A3 (T=8) | `A3_T8` | ablation: 8 time steps per post instead of 4 | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:18 | snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T8 |
| A4 (γ=1) | `A4_gamma1` | ablation: output leak γ = 1 (no forgetting) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:19 | snn_spiking_sprt.ipynb with SNN_VARIANT=A4 |
| A6 (roberta-base) | `A6_robertabase` | ablation: roberta-base encoder instead of MentalRoBERTa | 15/15 | FacebookAI/roberta-base | 2.14.0 | 2026-12-09 20:24 | snn_spiking_sprt.ipynb with SNN_VARIANT=A6 |
| B1 | `b1_logreg` | baseline: logistic regression on the running mean of post vectors | 5/5 | mental/mental-roberta-base | – | 2026-12-09 15:50 | b1_logreg_baseline.ipynb |
| B2 | `B2_sprt_tandem` | baseline: SPRT-TANDEM, TANDEM formula (authors' code) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:52 | b2_sprt_tandem.ipynb with B2_VARIANT=default |
| B2-obl | `B2_sprt_tandem_oblivious` | baseline: SPRT-TANDEM, oblivious formula (authors' code) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:51 | b2_sprt_tandem.ipynb |
| B3 | `B3_final_ce_proposal` | baseline: the same SNN trained with cross-entropy on the last post only | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 15:53 | b3_snn_full_timeline_ce.ipynb |

### Setup

From `main_proposal/fold*/config.json` (SNN):

| Setting | Value |
|---|---|
| Encoder (frozen) | mental/mental-roberta-base |
| Neurons per layer h | 128 |
| LIF layers | 2 |
| Time steps per post T | 4 |
| η (per-post loss weight) | 0.1 |
| Learning rate | 0.001 |
| Input dropout | 0 |
| Initial γ | 0.9 |
| Batch size (users) | 16 |
| Max epochs | 100 |
| Early-stopping patience | 10 |
| α (false-alarm level) | 0.1 |
| Latency penalty p | 0.1831 |
| Folds | [0, 1, 2, 3, 4] |
| Seeds | [0, 1, 2] |
| PyTorch | 2.14.0 |
| Device | cpu |

### Main results (test users, mean ± SD over runs)

| Model | Runs | F_lat | F1 | Precision | Recall | FAR | Posts to alarm | AUROC@1 | AUROC@3 | AUROC@5 | AUROC (all) | ECE (τ) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.299 ± 0.096 | 0.463 ± 0.113 | 0.866 ± 0.062 | 0.326 ± 0.108 | 0.108 ± 0.069 | 5.2 ± 1.8 | 0.567 ± 0.015 | 0.638 ± 0.034 | 0.653 ± 0.039 | 0.692 ± 0.058 | 0.094 ± 0.025 |
| A1 | 15 | 0.272 ± 0.093 | 0.437 ± 0.081 | 0.871 ± 0.045 | 0.297 ± 0.074 | 0.091 ± 0.039 | 5.7 ± 2.1 | 0.581 ± 0.031 | 0.623 ± 0.041 | 0.643 ± 0.045 | 0.675 ± 0.053 | 0.087 ± 0.025 |
| A8 | 15 | 0.276 ± 0.096 | 0.423 ± 0.119 | 0.868 ± 0.048 | 0.289 ± 0.106 | 0.090 ± 0.045 | 5.0 ± 1.4 | 0.574 ± 0.027 | 0.637 ± 0.035 | 0.647 ± 0.048 | 0.674 ± 0.055 | 0.089 ± 0.020 |
| B1 | 5 | 0.374 ± 0.089 | 0.377 ± 0.087 | 0.883 ± 0.036 | 0.245 ± 0.081 | 0.069 ± 0.045 | 1.1 ± 0.2 | 0.584 ± 0.035 | 0.665 ± 0.025 | 0.678 ± 0.045 | 0.703 ± 0.045 | 0.073 ± 0.027 |
| B2 | 15 | 0.199 ± 0.062 | 0.483 ± 0.091 | 0.876 ± 0.045 | 0.342 ± 0.095 | 0.103 ± 0.057 | 8.5 ± 1.3 | 0.588 ± 0.041 | 0.673 ± 0.025 | 0.680 ± 0.045 | 0.710 ± 0.024 | 0.098 ± 0.022 |
| B2-obl | 15 | 0.328 ± 0.046 | 0.523 ± 0.088 | 0.907 ± 0.063 | 0.374 ± 0.090 | 0.081 ± 0.060 | 5.2 ± 0.9 | 0.589 ± 0.042 | 0.675 ± 0.026 | 0.679 ± 0.047 | 0.707 ± 0.050 | 0.093 ± 0.013 |
| B3 | 15 | 0.320 ± 0.080 | 0.460 ± 0.084 | 0.895 ± 0.038 | 0.315 ± 0.078 | 0.075 ± 0.036 | 4.5 ± 1.7 | 0.571 ± 0.028 | 0.644 ± 0.037 | 0.664 ± 0.044 | 0.705 ± 0.051 | 0.085 ± 0.022 |

### Earliness relative to the onset of risk

| Model | Runs | F_lat (onset) | Flagged by onset | Flagged before onset | Correct alarms by onset | Lead (posts) | Lead (days) | Days to alarm | FAR |
|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.368 ± 0.104 | 0.069 ± 0.040 | 0.051 ± 0.033 | 0.205 ± 0.107 | -2.3 ± 1.4 | -58.1 ± 37.9 | 143.0 ± 65.9 | 0.108 ± 0.069 |
| A1 | 15 | 0.333 ± 0.093 | 0.052 ± 0.022 | 0.049 ± 0.028 | 0.175 ± 0.076 | -2.9 ± 1.8 | -54.8 ± 39.2 | 125.6 ± 42.2 | 0.091 ± 0.039 |
| A8 | 15 | 0.348 ± 0.108 | 0.065 ± 0.042 | 0.058 ± 0.028 | 0.212 ± 0.098 | -2.0 ± 0.8 | -35.1 ± 23.0 | 86.3 ± 36.8 | 0.090 ± 0.045 |
| B1 | 5 | 0.377 ± 0.087 | 0.201 ± 0.078 | 0.089 ± 0.041 | 0.812 ± 0.104 | 0.0 ± 0.0 | 0.0 ± 0.0 | 0.1 ± 0.2 | 0.069 ± 0.045 |
| B2 | 15 | 0.337 ± 0.096 | 0.066 ± 0.031 | 0.042 ± 0.022 | 0.188 ± 0.069 | -3.5 ± 1.5 | -87.9 ± 61.1 | 184.3 ± 56.9 | 0.103 ± 0.057 |
| B2-obl | 15 | 0.442 ± 0.078 | 0.104 ± 0.046 | 0.061 ± 0.025 | 0.272 ± 0.066 | -1.7 ± 0.6 | -39.9 ± 29.3 | 122.0 ± 36.8 | 0.081 ± 0.060 |
| B3 | 15 | 0.376 ± 0.088 | 0.061 ± 0.031 | 0.045 ± 0.024 | 0.190 ± 0.075 | -2.1 ± 1.2 | -52.5 ± 30.3 | 123.6 ± 47.2 | 0.075 ± 0.036 |

### Recall by risk level (users' most severe label)

| Model | Runs | All at-risk | Ideation | Behavior | Attempt |
|---|---|---|---|---|---|
| **SNN** | 15 | 0.326 ± 0.108 | 0.244 ± 0.102 | 0.404 ± 0.156 | 0.541 ± 0.149 |
| A1 | 15 | 0.297 ± 0.074 | 0.218 ± 0.079 | 0.378 ± 0.128 | 0.493 ± 0.105 |
| A8 | 15 | 0.289 ± 0.106 | 0.212 ± 0.110 | 0.375 ± 0.139 | 0.472 ± 0.127 |
| B1 | 5 | 0.245 ± 0.081 | 0.175 ± 0.114 | 0.279 ± 0.090 | 0.483 ± 0.227 |
| B2 | 15 | 0.342 ± 0.095 | 0.254 ± 0.114 | 0.468 ± 0.134 | 0.502 ± 0.102 |
| B2-obl | 15 | 0.374 ± 0.090 | 0.280 ± 0.082 | 0.480 ± 0.175 | 0.591 ± 0.116 |
| B3 | 15 | 0.315 ± 0.078 | 0.238 ± 0.081 | 0.395 ± 0.128 | 0.507 ± 0.107 |

### Proposal's hypothesis rule

The proposal's hypothesis is that the SNN beats SPRT-TANDEM (B2) and the non-spiking twin (A1) on F_lat and on calibration. Rule (as in `b2_sprt_tandem.ipynb` §9): the SNN's mean advantage exceeds one across-run SD (the larger of the two models' SDs) on F_lat and on raw ECE. Other models are listed for reference.

| Compared with | F_lat: SNN advantage vs SD | F_lat beats by > 1 SD | ECE: SNN advantage vs SD | ECE beats by > 1 SD | Rule |
|---|---|---|---|---|---|
| B2 (rule target) | 0.101 vs 0.096 | yes | -0.039 vs 0.043 | no | not met |
| B2-obl (rule target) | -0.028 vs 0.096 | no | -0.056 vs 0.043 | no | not met |
| A1 (rule target) | 0.027 vs 0.096 | no | -0.005 vs 0.053 | no | not met |
| A8 | 0.023 vs 0.096 | no | -0.035 vs 0.043 | no | not met |
| B1 | -0.075 vs 0.096 | no | -0.084 vs 0.043 | no | not met |
| B3 | -0.021 vs 0.096 | no | -0.016 vs 0.043 | no | not met |

### Paired comparisons with the SNN

**SNN vs A1** (ablation: non-spiking twin (sigmoid units instead of spikes))

| Metric | SNN | A1 | SNN − A1 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.272 ± 0.093 | 0.027 | 3/5 | 0.252 | 0.438 |
| F_lat (onset) | 0.368 ± 0.104 | 0.333 ± 0.093 | 0.036 | 4/5 | 0.169 | 0.312 |
| AUROC (all) | 0.692 ± 0.058 | 0.675 ± 0.053 | 0.017 | 4/5 | 0.135 | 0.125 |
| AUROC@1 | 0.567 ± 0.015 | 0.581 ± 0.031 | -0.014 | 2/5 | 0.121 | 0.438 |
| Recall | 0.326 ± 0.108 | 0.297 ± 0.074 | 0.029 | 4/5 | 0.208 | 0.312 |
| Flagged by onset | 0.069 ± 0.040 | 0.052 ± 0.022 | 0.017 | 3/5 | 0.117 | 0.312 |
| FAR | 0.108 ± 0.069 | 0.091 ± 0.039 | 0.017 | 2/5 | 0.248 | 0.625 |
| Posts to alarm | 5.2 ± 1.8 | 5.7 ± 2.1 | -0.5 | 3/5 | 0.313 | 0.500 |
| ECE raw | 0.153 ± 0.043 | 0.148 ± 0.053 | 0.005 | 2/5 | 0.639 | 0.812 |
| ECE (τ) | 0.094 ± 0.025 | 0.087 ± 0.025 | 0.008 | 1/5 | 0.121 | 0.312 |

**SNN vs A8** (ablation: time-aware output leak, γ per median gap instead of per post)

| Metric | SNN | A8 | SNN − A8 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.276 ± 0.096 | 0.023 | 3/5 | 0.359 | 0.312 |
| F_lat (onset) | 0.368 ± 0.104 | 0.348 ± 0.108 | 0.021 | 3/5 | 0.421 | 0.312 |
| AUROC (all) | 0.692 ± 0.058 | 0.674 ± 0.055 | 0.018 | 5/5 | 0.015 | 0.062 |
| AUROC@1 | 0.567 ± 0.015 | 0.574 ± 0.027 | -0.007 | 0/5 | 0.135 | 0.062 |
| Recall | 0.326 ± 0.108 | 0.289 ± 0.106 | 0.037 | 5/5 | 0.070 | 0.062 |
| Flagged by onset | 0.069 ± 0.040 | 0.065 ± 0.042 | 0.004 | 3/5 | 0.301 | 0.625 |
| FAR | 0.108 ± 0.069 | 0.090 ± 0.045 | 0.018 | 2/5 | 0.170 | 0.312 |
| Posts to alarm | 5.2 ± 1.8 | 5.0 ± 1.4 | 0.2 | 1/5 | 0.609 | 0.500 |
| ECE raw | 0.153 ± 0.043 | 0.117 ± 0.032 | 0.035 | 1/5 | 0.003 | 0.125 |
| ECE (τ) | 0.094 ± 0.025 | 0.089 ± 0.020 | 0.005 | 1/5 | 0.489 | 0.625 |

**SNN vs B1** (baseline: logistic regression on the running mean of post vectors)

| Metric | SNN | B1 | SNN − B1 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.374 ± 0.089 | -0.075 | 1/5 | – | 0.188 |
| F_lat (onset) | 0.368 ± 0.104 | 0.377 ± 0.087 | -0.009 | 3/5 | – | 1.000 |
| AUROC (all) | 0.692 ± 0.058 | 0.703 ± 0.045 | -0.011 | 1/5 | – | 0.188 |
| AUROC@1 | 0.567 ± 0.015 | 0.584 ± 0.035 | -0.017 | 1/5 | – | 0.438 |
| Recall | 0.326 ± 0.108 | 0.245 ± 0.081 | 0.081 | 4/5 | – | 0.188 |
| Flagged by onset | 0.069 ± 0.040 | 0.201 ± 0.078 | -0.132 | 0/5 | – | 0.062 |
| FAR | 0.108 ± 0.069 | 0.069 ± 0.045 | 0.039 | 1/5 | – | 0.375 |
| Posts to alarm | 5.2 ± 1.8 | 1.1 ± 0.2 | 4.1 | 0/5 | – | 0.062 |
| ECE raw | 0.153 ± 0.043 | 0.068 ± 0.032 | 0.084 | 1/5 | – | 0.125 |
| ECE (τ) | 0.094 ± 0.025 | 0.073 ± 0.027 | 0.022 | 1/5 | – | 0.188 |

**SNN vs B2** (baseline: SPRT-TANDEM, TANDEM formula (authors' code))

| Metric | SNN | B2 | SNN − B2 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.199 ± 0.062 | 0.101 | 5/5 | 0.003 | 0.062 |
| F_lat (onset) | 0.368 ± 0.104 | 0.337 ± 0.096 | 0.031 | 3/5 | 0.330 | 0.438 |
| AUROC (all) | 0.692 ± 0.058 | 0.710 ± 0.024 | -0.019 | 1/5 | 0.208 | 0.625 |
| AUROC@1 | 0.567 ± 0.015 | 0.588 ± 0.041 | -0.021 | 1/5 | 0.121 | 0.312 |
| Recall | 0.326 ± 0.108 | 0.342 ± 0.095 | -0.016 | 1/5 | 0.793 | 0.438 |
| Flagged by onset | 0.069 ± 0.040 | 0.066 ± 0.031 | 0.003 | 3/5 | 0.590 | 1.000 |
| FAR | 0.108 ± 0.069 | 0.103 ± 0.057 | 0.005 | 3/5 | 0.843 | 1.000 |
| Posts to alarm | 5.2 ± 1.8 | 8.5 ± 1.3 | -3.3 | 5/5 | 0.000 | 0.062 |
| ECE raw | 0.153 ± 0.043 | 0.114 ± 0.016 | 0.039 | 1/5 | 0.005 | 0.125 |
| ECE (τ) | 0.094 ± 0.025 | 0.098 ± 0.022 | -0.004 | 2/5 | 0.389 | 0.812 |

**SNN vs B2-obl** (baseline: SPRT-TANDEM, oblivious formula (authors' code))

| Metric | SNN | B2-obl | SNN − B2-obl | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.328 ± 0.046 | -0.028 | 1/5 | 0.229 | 0.312 |
| F_lat (onset) | 0.368 ± 0.104 | 0.442 ± 0.078 | -0.074 | 1/5 | 0.010 | 0.125 |
| AUROC (all) | 0.692 ± 0.058 | 0.707 ± 0.050 | -0.016 | 1/5 | 0.421 | 0.312 |
| AUROC@1 | 0.567 ± 0.015 | 0.589 ± 0.042 | -0.022 | 1/5 | 0.095 | 0.312 |
| Recall | 0.326 ± 0.108 | 0.374 ± 0.090 | -0.048 | 1/5 | 0.086 | 0.125 |
| Flagged by onset | 0.069 ± 0.040 | 0.104 ± 0.046 | -0.036 | 1/5 | 0.011 | 0.188 |
| FAR | 0.108 ± 0.069 | 0.081 ± 0.060 | 0.027 | 1/5 | 0.191 | 0.188 |
| Posts to alarm | 5.2 ± 1.8 | 5.2 ± 0.9 | -0.0 | 3/5 | 0.766 | 0.875 |
| ECE raw | 0.153 ± 0.043 | 0.096 ± 0.017 | 0.056 | 0/5 | 0.000 | 0.062 |
| ECE (τ) | 0.094 ± 0.025 | 0.093 ± 0.013 | 0.001 | 3/5 | 0.847 | 1.000 |

**SNN vs B3** (baseline: the same SNN trained with cross-entropy on the last post only)

| Metric | SNN | B3 | SNN − B3 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.299 ± 0.096 | 0.320 ± 0.080 | -0.021 | 1/5 | 0.169 | 0.438 |
| F_lat (onset) | 0.368 ± 0.104 | 0.376 ± 0.088 | -0.008 | 1/5 | 0.720 | 0.625 |
| AUROC (all) | 0.692 ± 0.058 | 0.705 ± 0.051 | -0.014 | 1/5 | 0.073 | 0.188 |
| AUROC@1 | 0.567 ± 0.015 | 0.571 ± 0.028 | -0.004 | 2/5 | 0.762 | 0.438 |
| Recall | 0.326 ± 0.108 | 0.315 ± 0.078 | 0.011 | 2/5 | 0.542 | 0.812 |
| Flagged by onset | 0.069 ± 0.040 | 0.061 ± 0.031 | 0.007 | 2/5 | 0.534 | 0.812 |
| FAR | 0.108 ± 0.069 | 0.075 ± 0.036 | 0.033 | 1/5 | 0.106 | 0.188 |
| Posts to alarm | 5.2 ± 1.8 | 4.5 ± 1.7 | 0.7 | 1/5 | 0.006 | 0.125 |
| ECE raw | 0.153 ± 0.043 | 0.137 ± 0.037 | 0.016 | 1/5 | 0.026 | 0.188 |
| ECE (τ) | 0.094 ± 0.025 | 0.085 ± 0.022 | 0.009 | 1/5 | 0.107 | 0.125 |


### Ablations of the SNN (one change each)

Each ablation changes one thing in the SNN; data, folds, seeds, training settings and the threshold rule are the same. Test users, mean ± SD over runs.

| Model | Change | Runs | F_lat | AUROC@1 | AUROC (all) | FAR | Posts to alarm | ECE raw | ECE (τ) | τ | Ops / post beyond the input layer | Synthetic check |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | none (the method) | 15 | 0.299 ± 0.096 | 0.567 ± 0.015 | 0.692 ± 0.058 | 0.108 ± 0.069 | 5.2 ± 1.8 | 0.153 ± 0.043 | 0.094 ± 0.025 | 2.37 ± 0.85 | 25,130 additions (measured) | – |
| A1 | non-spiking twin (sigmoid units instead of spikes) | 15 | 0.272 ± 0.093 | 0.581 ± 0.031 | 0.675 ± 0.053 | 0.091 ± 0.039 | 5.7 ± 2.1 | 0.148 ± 0.053 | 0.087 ± 0.025 | 2.20 ± 0.67 | 196,736 multiply-adds | – |
| A2 (1 layer) | one LIF layer instead of two | 15 | 0.242 ± 0.088 | 0.571 ± 0.041 | 0.673 ± 0.054 | 0.063 ± 0.043 | 5.4 ± 1.7 | 0.222 ± 0.046 | 0.087 ± 0.019 | 4.59 ± 1.22 | 10,276 additions (measured) | passed (AUROC gain +0.12) |
| A2 (no R) | no recurrence (R_l = 0) | 15 | 0.318 ± 0.070 | 0.574 ± 0.030 | 0.689 ± 0.057 | 0.070 ± 0.041 | 4.5 ± 1.2 | 0.144 ± 0.038 | 0.086 ± 0.016 | 2.40 ± 0.82 | 11,644 additions (measured) | **missed** (AUROC gain +0.10) |
| A3 (T=1) | 1 time step per post instead of 4 | 15 | 0.250 ± 0.079 | 0.523 ± 0.024 | 0.659 ± 0.051 | 0.092 ± 0.064 | 5.8 ± 1.4 | 0.108 ± 0.039 | 0.094 ± 0.021 | 1.54 ± 0.73 | 6,249 additions (measured) | passed (AUROC gain +0.28) |
| A3 (T=8) | 8 time steps per post instead of 4 | 15 | 0.311 ± 0.108 | 0.569 ± 0.027 | 0.685 ± 0.049 | 0.088 ± 0.049 | 4.2 ± 0.7 | 0.152 ± 0.041 | 0.089 ± 0.019 | 2.57 ± 0.59 | 52,009 additions (measured) | **missed** (AUROC gain +0.10; V does not drift) |
| A4 (γ=1) | output leak γ = 1 (no forgetting) | 15 | 0.258 ± 0.089 | 0.574 ± 0.024 | 0.677 ± 0.048 | 0.087 ± 0.043 | 6.0 ± 1.8 | 0.168 ± 0.037 | 0.093 ± 0.023 | 3.05 ± 1.18 | 24,613 additions (measured) | passed (AUROC gain +0.14) |
| A6 (roberta-base) | roberta-base encoder instead of MentalRoBERTa | 15 | 0.277 ± 0.052 | 0.573 ± 0.029 | 0.676 ± 0.041 | 0.081 ± 0.045 | 5.1 ± 0.9 | 0.152 ± 0.037 | 0.091 ± 0.025 | 2.55 ± 0.91 | 24,684 additions (measured) | passed (AUROC gain +0.13) |
| A8 | time-aware output leak, γ per median gap instead of per post | 15 | 0.276 ± 0.096 | 0.574 ± 0.027 | 0.674 ± 0.055 | 0.090 ± 0.045 | 5.0 ± 1.4 | 0.117 ± 0.032 | 0.089 ± 0.020 | 2.49 ± 1.04 | 25,795 additions (measured) | – |

Paired differences, Δ = ablation − SNN (mean over runs). In brackets: folds where the ablation is better (higher F_lat and AUROC; lower ECE and posts to alarm) / folds; exact signed-rank p over the paired runs / over the fold means.

| Ablation | Δ F_lat | Δ AUROC (all) | Δ AUROC@1 | Δ ECE raw | Δ Posts to alarm |
|---|---|---|---|---|---|
| A1 | -0.027 (2/5; p 0.252 / 0.438) | -0.017 (1/5; p 0.135 / 0.125) | +0.014 (3/5; p 0.121 / 0.438) | -0.005 (3/5; p 0.639 / 0.812) | +0.5 (2/5; p 0.313 / 0.500) |
| A2 (1 layer) | -0.057 (2/5; p 0.252 / 0.625) | -0.019 (1/5; p 0.151 / 0.125) | +0.004 (3/5; p 0.679 / 0.812) | +0.070 (0/5; p 0.000 / 0.062) | +0.2 (3/5; p 0.897 / 0.875) |
| A2 (no R) | +0.019 (3/5; p 0.303 / 0.812) | -0.003 (1/5; p 0.890 / 0.625) | +0.007 (3/5; p 0.303 / 0.625) | -0.009 (4/5; p 0.599 / 0.438) | -0.7 (4/5; p 0.043 / 0.125) |
| A3 (T=1) | -0.049 (1/5; p 0.035 / 0.125) | -0.033 (1/5; p 0.055 / 0.125) | -0.044 (0/5; p 0.000 / 0.062) | -0.045 (4/5; p 0.002 / 0.125) | +0.6 (1/5; p 0.125 / 0.188) |
| A3 (T=8) | +0.012 (2/5; p 0.679 / 1.000) | -0.006 (2/5; p 0.303 / 0.625) | +0.002 (4/5; p 0.679 / 0.625) | -0.000 (3/5; p 0.804 / 1.000) | -1.0 (5/5; p 0.027 / 0.062) |
| A4 (γ=1) | -0.042 (2/5; p 0.095 / 0.312) | -0.014 (1/5; p 0.034 / 0.312) | +0.007 (5/5; p 0.421 / 0.062) | +0.015 (1/5; p 0.121 / 0.125) | +0.8 (0/5; p 0.010 / 0.062) |
| A6 (roberta-base) | -0.022 (2/5; p 0.330 / 0.625) | -0.016 (1/5; p 0.041 / 0.312) | +0.005 (4/5; p 0.524 / 0.312) | -0.001 (3/5; p 0.934 / 1.000) | -0.1 (3/5; p 0.979 / 0.875) |
| A8 | -0.023 (2/5; p 0.359 / 0.312) | -0.018 (0/5; p 0.015 / 0.062) | +0.007 (5/5; p 0.135 / 0.062) | -0.035 (4/5; p 0.003 / 0.125) | -0.2 (2/5; p 0.609 / 0.500) |

### False alarms and the α guarantee

The conformal threshold bounds the *expected* false-alarm rate of a new not-at-risk user by α; single runs can exceed it. The guarantee check compares each model's FAR with what the guarantee predicts for this number of calibration and test users (see *Metric definitions*). Here n₀ = 44 not-at-risk calibration users and m = 55 not-at-risk test users per fold.

| Model | FAR | α | Expected FAR under the guarantee | Predicted SD per run | z | Consistent with the guarantee | Runs with FAR > α: observed / predicted |
|---|---|---|---|---|---|---|---|
| SNN | 0.108 ± 0.069 | 0.1 | 0.089 | 0.057 | 0.75 | yes | 53% / 37% |
| A1 | 0.091 ± 0.039 | 0.1 | 0.089 | 0.057 | 0.08 | yes | 40% / 37% |
| A8 | 0.090 ± 0.045 | 0.1 | 0.089 | 0.057 | 0.03 | yes | 40% / 37% |
| A2 (1 layer) | 0.063 ± 0.043 | 0.1 | 0.089 | 0.057 | -1.02 | yes | 20% / 37% |
| A2 (no R) | 0.070 ± 0.041 | 0.1 | 0.089 | 0.057 | -0.73 | yes | 20% / 37% |
| A3 (T=1) | 0.092 ± 0.064 | 0.1 | 0.089 | 0.057 | 0.13 | yes | 47% / 37% |
| A3 (T=8) | 0.088 ± 0.049 | 0.1 | 0.089 | 0.057 | -0.02 | yes | 47% / 37% |
| A4 (γ=1) | 0.087 ± 0.043 | 0.1 | 0.089 | 0.057 | -0.06 | yes | 40% / 37% |
| A6 (roberta-base) | 0.081 ± 0.045 | 0.1 | 0.089 | 0.057 | -0.30 | yes | 27% / 37% |
| B1 | 0.069 ± 0.045 | 0.1 | 0.089 | 0.057 | -0.78 | yes | 20% / 37% |
| B2 | 0.103 ± 0.057 | 0.1 | 0.089 | 0.057 | 0.56 | yes | 47% / 37% |
| B2-obl | 0.081 ± 0.060 | 0.1 | 0.089 | 0.057 | -0.30 | yes | 40% / 37% |
| B3 | 0.075 ± 0.036 | 0.1 | 0.089 | 0.057 | -0.54 | yes | 13% / 37% |

False alarms by the label of the not-at-risk user (C-SSRS: Indicator or Supportive; on KDD 2023 every not-at-risk user is Indicator) and by timeline length (posts), and the miss rate (1 − recall):

| Model | FAR Indicator | FAR Supportive | Miss rate | FAR by timeline length |
|---|---|---|---|---|
| SNN | 0.108 ± 0.069 | – | 0.674 ± 0.108 | 1-3 posts: 0.045 ± 0.075; 4-10 posts: 0.119 ± 0.081; 11+ posts: 0.159 ± 0.127 |
| A1 | 0.091 ± 0.039 | – | 0.703 ± 0.074 | 1-3 posts: 0.039 ± 0.058; 4-10 posts: 0.095 ± 0.045; 11+ posts: 0.144 ± 0.113 |
| A8 | 0.090 ± 0.045 | – | 0.711 ± 0.106 | 1-3 posts: 0.052 ± 0.075; 4-10 posts: 0.088 ± 0.048; 11+ posts: 0.144 ± 0.117 |
| A2 (1 layer) | 0.063 ± 0.043 | – | 0.754 ± 0.073 | 1-3 posts: 0.020 ± 0.055; 4-10 posts: 0.053 ± 0.061; 11+ posts: 0.139 ± 0.102 |
| A2 (no R) | 0.070 ± 0.041 | – | 0.692 ± 0.063 | 1-3 posts: 0.037 ± 0.055; 4-10 posts: 0.069 ± 0.055; 11+ posts: 0.114 ± 0.095 |
| A3 (T=1) | 0.092 ± 0.064 | – | 0.716 ± 0.094 | 1-3 posts: 0.043 ± 0.056; 4-10 posts: 0.087 ± 0.065; 11+ posts: 0.168 ± 0.148 |
| A3 (T=8) | 0.088 ± 0.049 | – | 0.701 ± 0.121 | 1-3 posts: 0.048 ± 0.065; 4-10 posts: 0.091 ± 0.057; 11+ posts: 0.140 ± 0.138 |
| A4 (γ=1) | 0.087 ± 0.043 | – | 0.699 ± 0.100 | 1-3 posts: 0.029 ± 0.050; 4-10 posts: 0.090 ± 0.062; 11+ posts: 0.157 ± 0.144 |
| A6 (roberta-base) | 0.081 ± 0.045 | – | 0.708 ± 0.080 | 1-3 posts: 0.029 ± 0.050; 4-10 posts: 0.070 ± 0.048; 11+ posts: 0.178 ± 0.141 |
| B1 | 0.069 ± 0.045 | – | 0.755 ± 0.081 | 1-3 posts: 0.043 ± 0.060; 4-10 posts: 0.106 ± 0.082; 11+ posts: 0.020 ± 0.045 |
| B2 | 0.103 ± 0.057 | – | 0.658 ± 0.095 | 1-3 posts: 0.025 ± 0.052; 4-10 posts: 0.050 ± 0.055; 11+ posts: 0.319 ± 0.159 |
| B2-obl | 0.081 ± 0.060 | – | 0.626 ± 0.090 | 1-3 posts: 0.037 ± 0.055; 4-10 posts: 0.070 ± 0.071; 11+ posts: 0.157 ± 0.093 |
| B3 | 0.075 ± 0.036 | – | 0.685 ± 0.078 | 1-3 posts: 0.043 ± 0.056; 4-10 posts: 0.064 ± 0.062; 11+ posts: 0.152 ± 0.113 |

### Calibration

| Model | Runs | ECE raw | ECE (τ) | Brier raw | Brier (τ) | τ | θ̂ |
|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.153 ± 0.043 | 0.094 ± 0.025 | 0.225 ± 0.027 | 0.209 ± 0.013 | 2.37 ± 0.85 | 2.21 ± 1.03 |
| A1 | 15 | 0.148 ± 0.053 | 0.087 ± 0.025 | 0.228 ± 0.028 | 0.211 ± 0.014 | 2.20 ± 0.67 | 1.95 ± 0.66 |
| A8 | 15 | 0.117 ± 0.032 | 0.089 ± 0.020 | 0.214 ± 0.019 | 0.208 ± 0.010 | 2.49 ± 1.04 | 2.33 ± 1.18 |
| B1 | 5 | 0.068 ± 0.032 | 0.073 ± 0.027 | 0.202 ± 0.006 | 0.201 ± 0.007 | 0.90 ± 0.09 | 1.06 ± 0.33 |
| B2 | 15 | 0.114 ± 0.016 | 0.098 ± 0.022 | 0.209 ± 0.006 | 0.207 ± 0.005 | 1.37 ± 0.25 | 1.82 ± 0.56 |
| B2-obl | 15 | 0.096 ± 0.017 | 0.093 ± 0.013 | 0.203 ± 0.008 | 0.202 ± 0.007 | 1.09 ± 0.18 | 1.40 ± 0.49 |
| B3 | 15 | 0.137 ± 0.037 | 0.085 ± 0.022 | 0.218 ± 0.024 | 0.205 ± 0.010 | 2.09 ± 0.56 | 2.23 ± 0.80 |

### Spiking activity, cost and leaks

| Model | Runs | Firing L1 | Firing L2 | SynOps / post | Dense-equivalent MACs / post | Input-layer MACs / post (W₁x, shared) | γ | Half-life (posts or Δ0) | Half-life (days) | β̄ L1 | β̄ L2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.170 ± 0.011 | 0.044 ± 0.006 | 25,130 ± 1,467 | 196,736 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A1 | 15 | 0.191 ± 0.013 | 0.114 ± 0.010 | – | 196,736 ± 0 | 98,304 ± 0 | 0.898 ± 0.001 | 6.4 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A8 | 15 | 0.173 ± 0.011 | 0.047 ± 0.006 | 25,795 ± 1,656 | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | 84.4 ± 0.3 | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A2 (1 layer) | 15 | 0.156 ± 0.013 | – | 10,276 ± 830 | 65,664 ± 0 | 98,304 ± 0 | 0.897 ± 0.000 | 6.4 ± 0.0 | – | 0.900 ± 0.000 | – |
| A2 (no R) | 15 | 0.177 ± 0.012 | 0.040 ± 0.006 | 11,644 ± 796 | 65,664 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A3 (T=1) | 15 | 0.164 ± 0.018 | 0.053 ± 0.019 | 6,249 ± 849 | 49,280 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A3 (T=8) | 15 | 0.178 ± 0.011 | 0.041 ± 0.007 | 52,009 ± 3,236 | 393,344 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.4 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A4 (γ=1) | 15 | 0.167 ± 0.010 | 0.042 ± 0.006 | 24,613 ± 1,386 | 196,736 ± 0 | 98,304 ± 0 | 1.000 ± 0.000 | ∞ | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A6 (roberta-base) | 15 | 0.167 ± 0.010 | 0.043 ± 0.006 | 24,684 ± 1,400 | 196,736 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| B3 | 15 | 0.170 ± 0.009 | 0.044 ± 0.006 | 25,206 ± 1,274 | 196,736 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |

### Training behaviour

| Model | Best epoch | Runs with best epoch ≤ 2 | Epochs run | Minutes / run | Notes |
|---|---|---|---|---|---|
| SNN | 1.2 (range 1–2) | 15/15 | 11.2 | 0.04 ± 0.00 |  |
| A1 | 1.5 (range 1–3) | 13/15 | 11.5 | 0.04 ± 0.00 |  |
| A8 | 1.3 (range 1–2) | 15/15 | 11.3 | 0.04 ± 0.00 |  |
| A2 (1 layer) | 2.0 (range 1–3) | 13/15 | 12.0 | 0.03 ± 0.00 |  |
| A2 (no R) | 1.4 (range 1–3) | 14/15 | 11.4 | 0.03 ± 0.00 |  |
| A3 (T=1) | 1.2 (range 1–2) | 15/15 | 11.2 | 0.02 ± 0.00 |  |
| A3 (T=8) | 1.4 (range 1–2) | 15/15 | 11.4 | 0.08 ± 0.00 |  |
| A4 (γ=1) | 1.3 (range 1–2) | 15/15 | 11.3 | 0.04 ± 0.00 |  |
| A6 (roberta-base) | 1.3 (range 1–2) | 15/15 | 11.3 | 0.04 ± 0.00 |  |
| B1 | – | – | – | 0.01 ± 0.00 | C chosen: 0.003, 0.01, 0.003, 0.003, 0.001 |
| B2 | 14.7 (range 11–19) | 0/15 | 24.7 | 0.06 ± 0.01 |  |
| B2-obl | 13.6 (range 9–22) | 0/15 | 23.6 | 0.05 ± 0.01 |  |
| B3 | 1.3 (range 1–2) | 15/15 | 11.3 | 0.04 ± 0.00 |  |

### Robustness: short timelines and post order (A7)

Reversed/shuffled: the same model reads every calibration and test timeline in another order (threshold recomputed). Small changes mean the score adds up evidence rather than using the order.

| Model | Runs | F_lat, K≥3 | FAR, K≥3 | AUROC, K≥3 | F_lat, untruncated | F_lat, reversed | F_lat, shuffled | AUROC, reversed | AUROC, shuffled |
|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.299 ± 0.096 | 0.111 ± 0.071 | 0.688 ± 0.055 | 0.299 ± 0.096 | 0.337 ± 0.080 | 0.298 ± 0.097 | 0.695 ± 0.057 | 0.694 ± 0.057 |
| A1 | 15 | 0.272 ± 0.093 | 0.093 ± 0.040 | 0.672 ± 0.052 | 0.272 ± 0.093 | 0.314 ± 0.077 | 0.288 ± 0.094 | 0.695 ± 0.046 | 0.680 ± 0.047 |
| A8 | 15 | 0.276 ± 0.096 | 0.092 ± 0.046 | 0.670 ± 0.053 | 0.276 ± 0.096 | 0.301 ± 0.101 | 0.302 ± 0.134 | 0.663 ± 0.057 | 0.663 ± 0.034 |
| B1 | 5 | 0.374 ± 0.089 | 0.071 ± 0.047 | 0.698 ± 0.041 | 0.374 ± 0.089 | 0.434 ± 0.100 | 0.446 ± 0.131 | 0.703 ± 0.045 | 0.703 ± 0.045 |
| B2 | 15 | 0.199 ± 0.062 | 0.106 ± 0.058 | 0.704 ± 0.025 | 0.199 ± 0.062 | 0.177 ± 0.070 | 0.192 ± 0.074 | 0.700 ± 0.022 | 0.702 ± 0.024 |
| B2-obl | 15 | 0.328 ± 0.046 | 0.084 ± 0.061 | 0.700 ± 0.050 | 0.328 ± 0.046 | 0.356 ± 0.042 | 0.343 ± 0.063 | 0.694 ± 0.040 | 0.705 ± 0.033 |
| B3 | 15 | 0.320 ± 0.080 | 0.077 ± 0.037 | 0.703 ± 0.048 | 0.320 ± 0.080 | 0.342 ± 0.097 | 0.327 ± 0.095 | 0.701 ± 0.050 | 0.700 ± 0.048 |

### Post-level analysis

Does the score single out the posts that are themselves labelled at risk? AUROC of the per-post score against the post's own label (mean ± SD over runs).

| Model | V_k, all test posts | e_k, all test posts | V_k, within at-risk users | e_k, within at-risk users |
|---|---|---|---|---|
| SNN | 0.654 ± 0.027 | 0.737 ± 0.033 | 0.619 ± 0.032 | 0.720 ± 0.035 |
| A1 | 0.641 ± 0.023 | 0.709 ± 0.022 | 0.604 ± 0.020 | 0.684 ± 0.026 |
| A8 | 0.664 ± 0.027 | 0.736 ± 0.034 | 0.632 ± 0.033 | 0.718 ± 0.035 |
| B1 | 0.731 ± 0.019 | – | 0.706 ± 0.023 | – |
| B2 | 0.671 ± 0.011 | – | 0.629 ± 0.015 | – |
| B2-obl | 0.727 ± 0.019 | – | 0.694 ± 0.021 | – |
| B3 | 0.669 ± 0.023 | 0.754 ± 0.028 | 0.633 ± 0.023 | 0.735 ± 0.029 |

Mean temperature-scaled risk $\hat p_k$ at posts relative to the onset (0 = first at-risk post), at-risk test users; last column: mean over all posts of users never at risk.

| Model | -3 | -2 | -1 | 0 (onset) | +1 | +2 | +3 | Never at risk |
|---|---|---|---|---|---|---|---|---|
| SNN | 0.663 | 0.662 | 0.664 | 0.692 | 0.713 | 0.726 | 0.734 | 0.657 |
| A1 | 0.647 | 0.648 | 0.650 | 0.670 | 0.694 | 0.709 | 0.718 | 0.636 |
| A8 | 0.654 | 0.652 | 0.655 | 0.687 | 0.704 | 0.711 | 0.716 | 0.649 |
| B1 | 0.624 | 0.629 | 0.641 | 0.726 | 0.721 | 0.715 | 0.712 | 0.632 |
| B2 | 0.643 | 0.646 | 0.653 | 0.710 | 0.718 | 0.725 | 0.743 | 0.664 |
| B2-obl | 0.634 | 0.638 | 0.647 | 0.719 | 0.727 | 0.730 | 0.752 | 0.649 |
| B3 | 0.651 | 0.652 | 0.656 | 0.691 | 0.713 | 0.725 | 0.734 | 0.641 |

### Figures

![recall_by_history](figures/kdd2023/recall_by_history.png)  
`figures/kdd2023/recall_by_history.png` (PDF next to it)

![score_growth](figures/kdd2023/score_growth.png)  
`figures/kdd2023/score_growth.png` (PDF next to it)

![onset_curve](figures/kdd2023/onset_curve.png)  
`figures/kdd2023/onset_curve.png` (PDF next to it)

![reliability](figures/kdd2023/reliability.png)  
`figures/kdd2023/reliability.png` (PDF next to it)

![training_curves](figures/kdd2023/training_curves.png)  
`figures/kdd2023/training_curves.png` (PDF next to it)

![hypothesis_test](figures/kdd2023/hypothesis_test.png)  
`figures/kdd2023/hypothesis_test.png` (PDF next to it)

![ablations](figures/kdd2023/ablations.png)  
`figures/kdd2023/ablations.png` (PDF next to it)

## Reddit C-SSRS, Gaur et al. 2019 (user-level labels, no timestamps)

Data `data/`, runs `runs/`.

### Data

|  |  |
|---|---|
| Users / posts | 500 / 9,127 |
| At risk (users) | 293 (58.6%) |
| User labels | Ideation 171, Supportive 108, Indicator 99, Behavior 77, Attempt 45 |
| Posts per user | median 8 (IQR 3–22), max 292; 147 users with ≤ 3 posts, 64 with 1 |
| Words per post | median 44, 90th percentile 167 |
| Truncated timelines | 28 |
| Splits (fold 0) | fit 240, val 80, cal 80, test 100; not-at-risk calibration users n0 per fold: [33, 33, 33, 33, 33] |

Details and known issues: `data/README.md`.

### Key numbers

- **SNN:** F_lat 0.394 ± 0.160, AUROC (all posts) 0.766 ± 0.046, AUROC after 1 post 0.700 ± 0.058, FAR 0.074 ± 0.064 (α = 0.1), median posts to alarm 5.0 ± 2.6, ECE (τ) 0.139 ± 0.029.
- **α guarantee (SNN):** observed FAR 0.074; expected under the guarantee 0.088 (predicted SD per run 0.065); z = -0.50: consistent with the guarantee.
- **Ablations, F_lat minus the SNN's:** A1 -0.054 (SNN better in 4/5 folds); A2 (1 layer) -0.134 (SNN better in 5/5 folds); A2 (no R) -0.006 (SNN better in 3/5 folds); A3 (T=1) -0.033 (SNN better in 3/5 folds); A3 (T=8) -0.058 (SNN better in 4/5 folds); A4 (γ=1) -0.075 (SNN better in 4/5 folds); A6 (roberta-base) -0.009 (SNN better in 3/5 folds).
- **F_lat ranking:** B1 0.575 > B2-obl 0.407 > SNN-v1 0.401 > SNN 0.394 > B3 0.340 > A1 0.339 > B2 0.114.
- **AUROC (all posts) ranking:** B1 0.775 > B2-obl 0.774 > SNN 0.766 > SNN-v1 0.762 > A1 0.757 > B3 0.753 > B2 0.748.

### Runs

| Model | Folder | What | Runs | Encoder | PyTorch | Updated | Notebook |
|---|---|---|---|---|---|---|---|
| SNN | `main_proposal` | Spiking SPRT, proposal settings (the method) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-10 17:14 | snn_spiking_sprt.ipynb |
| SNN-v1 | `main` | Spiking SPRT v1: proposal settings on the raw C-SSRS text (before the v2 text repair) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-10 00:05 | snn_spiking_sprt.ipynb v1 |
| A1 | `A1_nonspiking` | ablation: non-spiking twin (sigmoid units instead of spikes) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-10 17:09 | snn_spiking_sprt.ipynb with SNN_VARIANT=A1 |
| A2 (1 layer) | `A2_1layer` | ablation: one LIF layer instead of two | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:25 | snn_spiking_sprt.ipynb with SNN_VARIANT=A2_1layer |
| A2 (no R) | `A2_norec` | ablation: no recurrence (R_l = 0) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:26 | snn_spiking_sprt.ipynb with SNN_VARIANT=A2_norec |
| A3 (T=1) | `A3_T1` | ablation: 1 time step per post instead of 4 | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:27 | snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T1 |
| A3 (T=8) | `A3_T8` | ablation: 8 time steps per post instead of 4 | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:29 | snn_spiking_sprt.ipynb with SNN_VARIANT=A3_T8 |
| A4 (γ=1) | `A4_gamma1` | ablation: output leak γ = 1 (no forgetting) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-12-09 20:30 | snn_spiking_sprt.ipynb with SNN_VARIANT=A4 |
| A6 (roberta-base) | `A6_robertabase` | ablation: roberta-base encoder instead of MentalRoBERTa | 15/15 | FacebookAI/roberta-base | 2.14.0 | 2026-12-09 20:34 | snn_spiking_sprt.ipynb with SNN_VARIANT=A6 |
| B1 | `b1_logreg` | baseline: logistic regression on the running mean of post vectors | 5/5 | mental/mental-roberta-base | – | 2026-11-10 17:05 | b1_logreg_baseline.ipynb |
| B2 | `B2_sprt_tandem` | baseline: SPRT-TANDEM, TANDEM formula (authors' code) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-11 15:20 | b2_sprt_tandem.ipynb with B2_VARIANT=default |
| B2-obl | `B2_sprt_tandem_oblivious` | baseline: SPRT-TANDEM, oblivious formula (authors' code) | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-11 15:46 | b2_sprt_tandem.ipynb |
| B3 | `B3_final_ce_proposal` | baseline: the same SNN trained with cross-entropy on the last post only | 15/15 | mental/mental-roberta-base | 2.14.0 | 2026-11-11 15:24 | b3_snn_full_timeline_ce.ipynb |

### Setup

From `main_proposal/fold*/config.json` (SNN):

| Setting | Value |
|---|---|
| Encoder (frozen) | mental/mental-roberta-base |
| Neurons per layer h | 128 |
| LIF layers | 2 |
| Time steps per post T | 4 |
| η (per-post loss weight) | 0.1 |
| Learning rate | 0.001 |
| Input dropout | 0 |
| Initial γ | 0.9 |
| Batch size (users) | 16 |
| Max epochs | 100 |
| Early-stopping patience | 10 |
| α (false-alarm level) | 0.1 |
| Latency penalty p | 0.1569 |
| Folds | [0, 1, 2, 3, 4] |
| Seeds | [0, 1, 2] |
| PyTorch | 2.14.0 |
| Device | cpu |

### Main results (test users, mean ± SD over runs)

| Model | Runs | F_lat | F1 | Precision | Recall | FAR | Posts to alarm | AUROC@1 | AUROC@3 | AUROC@5 | AUROC (all) | ECE (τ) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.394 ± 0.160 | 0.530 ± 0.142 | 0.886 ± 0.078 | 0.392 ± 0.132 | 0.074 ± 0.064 | 5.0 ± 2.6 | 0.700 ± 0.058 | 0.746 ± 0.046 | 0.755 ± 0.047 | 0.766 ± 0.046 | 0.139 ± 0.029 |
| SNN-v1 | 15 | 0.401 ± 0.157 | 0.532 ± 0.139 | 0.889 ± 0.078 | 0.394 ± 0.133 | 0.074 ± 0.062 | 4.8 ± 2.4 | 0.694 ± 0.060 | 0.741 ± 0.045 | 0.752 ± 0.054 | 0.762 ± 0.048 | 0.135 ± 0.032 |
| A1 | 15 | 0.339 ± 0.143 | 0.495 ± 0.134 | 0.868 ± 0.073 | 0.358 ± 0.126 | 0.077 ± 0.049 | 5.6 ± 2.0 | 0.697 ± 0.065 | 0.731 ± 0.058 | 0.742 ± 0.057 | 0.757 ± 0.056 | 0.142 ± 0.027 |
| B1 | 5 | 0.575 ± 0.071 | 0.575 ± 0.071 | 0.902 ± 0.136 | 0.433 ± 0.084 | 0.091 ± 0.141 | 1.0 ± 0.0 | 0.713 ± 0.067 | 0.762 ± 0.046 | 0.776 ± 0.050 | 0.775 ± 0.048 | 0.121 ± 0.029 |
| B2 | 15 | 0.114 ± 0.092 | 0.353 ± 0.126 | 0.853 ± 0.086 | 0.230 ± 0.106 | 0.051 ± 0.027 | 13.5 ± 4.9 | 0.712 ± 0.066 | 0.762 ± 0.044 | 0.770 ± 0.047 | 0.748 ± 0.046 | 0.131 ± 0.041 |
| B2-obl | 15 | 0.407 ± 0.141 | 0.536 ± 0.141 | 0.882 ± 0.075 | 0.399 ± 0.138 | 0.077 ± 0.059 | 4.4 ± 1.3 | 0.713 ± 0.064 | 0.763 ± 0.041 | 0.767 ± 0.047 | 0.774 ± 0.047 | 0.098 ± 0.028 |
| B3 | 15 | 0.340 ± 0.160 | 0.496 ± 0.123 | 0.875 ± 0.101 | 0.357 ± 0.114 | 0.077 ± 0.077 | 5.9 ± 3.1 | 0.672 ± 0.057 | 0.728 ± 0.048 | 0.733 ± 0.046 | 0.753 ± 0.051 | 0.140 ± 0.024 |

### Proposal's hypothesis rule

The proposal's hypothesis is that the SNN beats SPRT-TANDEM (B2) and the non-spiking twin (A1) on F_lat and on calibration. Rule (as in `b2_sprt_tandem.ipynb` §9): the SNN's mean advantage exceeds one across-run SD (the larger of the two models' SDs) on F_lat and on raw ECE. Other models are listed for reference.

| Compared with | F_lat: SNN advantage vs SD | F_lat beats by > 1 SD | ECE: SNN advantage vs SD | ECE beats by > 1 SD | Rule |
|---|---|---|---|---|---|
| B2 (rule target) | 0.280 vs 0.160 | yes | -0.026 vs 0.048 | no | not met |
| B2-obl (rule target) | -0.013 vs 0.160 | no | -0.062 vs 0.030 | no | not met |
| A1 (rule target) | 0.054 vs 0.160 | no | 0.002 vs 0.039 | no | not met |
| SNN-v1 | -0.007 vs 0.160 | no | 0.003 vs 0.033 | no | not met |
| B1 | -0.181 vs 0.160 | no | -0.048 vs 0.030 | no | not met |
| B3 | 0.054 vs 0.160 | no | -0.003 vs 0.030 | no | not met |

### Paired comparisons with the SNN

**SNN vs SNN-v1** (Spiking SPRT v1: proposal settings on the raw C-SSRS text (before the v2 text repair))

| Metric | SNN | SNN-v1 | SNN − SNN-v1 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.401 ± 0.157 | -0.007 | 2/5 | 0.296 | 0.625 |
| AUROC (all) | 0.766 ± 0.046 | 0.762 ± 0.048 | 0.004 | 4/5 | 0.389 | 0.312 |
| AUROC@1 | 0.700 ± 0.058 | 0.694 ± 0.060 | 0.006 | 3/5 | 0.156 | 0.625 |
| Recall | 0.392 ± 0.132 | 0.394 ± 0.133 | -0.002 | 2/5 | 0.802 | 1.000 |
| FAR | 0.074 ± 0.064 | 0.074 ± 0.062 | -0.000 | 2/5 | 1.000 | 0.875 |
| Posts to alarm | 5.0 ± 2.6 | 4.8 ± 2.4 | 0.2 | 0/5 | 0.125 | 0.500 |
| ECE raw | 0.168 ± 0.030 | 0.171 ± 0.033 | -0.003 | 2/5 | 0.639 | 1.000 |
| ECE (τ) | 0.139 ± 0.029 | 0.135 ± 0.032 | 0.004 | 1/5 | 0.847 | 0.312 |

**SNN vs A1** (ablation: non-spiking twin (sigmoid units instead of spikes))

| Metric | SNN | A1 | SNN − A1 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.339 ± 0.143 | 0.054 | 4/5 | 0.095 | 0.188 |
| AUROC (all) | 0.766 ± 0.046 | 0.757 ± 0.056 | 0.009 | 3/5 | 0.229 | 0.625 |
| AUROC@1 | 0.700 ± 0.058 | 0.697 ± 0.065 | 0.003 | 3/5 | 0.639 | 0.812 |
| Recall | 0.392 ± 0.132 | 0.358 ± 0.126 | 0.034 | 3/5 | 0.416 | 0.312 |
| FAR | 0.074 ± 0.064 | 0.077 ± 0.049 | -0.003 | 3/5 | 0.554 | 0.625 |
| Posts to alarm | 5.0 ± 2.6 | 5.6 ± 2.0 | -0.7 | 4/5 | 0.080 | 0.438 |
| ECE raw | 0.168 ± 0.030 | 0.171 ± 0.039 | -0.002 | 3/5 | 0.890 | 1.000 |
| ECE (τ) | 0.139 ± 0.029 | 0.142 ± 0.027 | -0.003 | 3/5 | 0.639 | 0.625 |

**SNN vs B1** (baseline: logistic regression on the running mean of post vectors)

| Metric | SNN | B1 | SNN − B1 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.575 ± 0.071 | -0.181 | 0/5 | – | 0.062 |
| AUROC (all) | 0.766 ± 0.046 | 0.775 ± 0.048 | -0.009 | 1/5 | – | 0.438 |
| AUROC@1 | 0.700 ± 0.058 | 0.713 ± 0.067 | -0.013 | 2/5 | – | 0.312 |
| Recall | 0.392 ± 0.132 | 0.433 ± 0.084 | -0.042 | 1/5 | – | 0.500 |
| FAR | 0.074 ± 0.064 | 0.091 ± 0.141 | -0.017 | 2/5 | – | 1.000 |
| Posts to alarm | 5.0 ± 2.6 | 1.0 ± 0.0 | 4.0 | 0/5 | – | 0.062 |
| ECE raw | 0.168 ± 0.030 | 0.121 ± 0.030 | 0.048 | 0/5 | – | 0.062 |
| ECE (τ) | 0.139 ± 0.029 | 0.121 ± 0.029 | 0.018 | 1/5 | – | 0.438 |

**SNN vs B2** (baseline: SPRT-TANDEM, TANDEM formula (authors' code))

| Metric | SNN | B2 | SNN − B2 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.114 ± 0.092 | 0.280 | 5/5 | 0.000 | 0.062 |
| AUROC (all) | 0.766 ± 0.046 | 0.748 ± 0.046 | 0.018 | 5/5 | 0.005 | 0.062 |
| AUROC@1 | 0.700 ± 0.058 | 0.712 ± 0.066 | -0.012 | 2/5 | 0.229 | 0.438 |
| Recall | 0.392 ± 0.132 | 0.230 ± 0.106 | 0.162 | 4/5 | 0.002 | 0.125 |
| FAR | 0.074 ± 0.064 | 0.051 ± 0.027 | 0.022 | 2/5 | 0.234 | 0.312 |
| Posts to alarm | 5.0 ± 2.6 | 13.5 ± 4.9 | -8.5 | 5/5 | 0.000 | 0.062 |
| ECE raw | 0.168 ± 0.030 | 0.142 ± 0.048 | 0.026 | 1/5 | 0.083 | 0.312 |
| ECE (τ) | 0.139 ± 0.029 | 0.131 ± 0.041 | 0.008 | 2/5 | 0.561 | 0.812 |

**SNN vs B2-obl** (baseline: SPRT-TANDEM, oblivious formula (authors' code))

| Metric | SNN | B2-obl | SNN − B2-obl | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.407 ± 0.141 | -0.013 | 2/5 | 0.421 | 0.625 |
| AUROC (all) | 0.766 ± 0.046 | 0.774 ± 0.047 | -0.007 | 1/5 | 0.213 | 0.438 |
| AUROC@1 | 0.700 ± 0.058 | 0.713 ± 0.064 | -0.013 | 1/5 | 0.083 | 0.312 |
| Recall | 0.392 ± 0.132 | 0.399 ± 0.138 | -0.008 | 1/5 | 0.571 | 0.625 |
| FAR | 0.074 ± 0.064 | 0.077 ± 0.059 | -0.003 | 2/5 | 0.484 | 1.000 |
| Posts to alarm | 5.0 ± 2.6 | 4.4 ± 1.3 | 0.6 | 2/5 | 0.357 | 0.812 |
| ECE raw | 0.168 ± 0.030 | 0.107 ± 0.026 | 0.062 | 0/5 | 0.000 | 0.062 |
| ECE (τ) | 0.139 ± 0.029 | 0.098 ± 0.028 | 0.042 | 0/5 | 0.000 | 0.062 |

**SNN vs B3** (baseline: the same SNN trained with cross-entropy on the last post only)

| Metric | SNN | B3 | SNN − B3 | Folds favouring SNN | p (runs) | p (folds) |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.340 ± 0.160 | 0.054 | 5/5 | 0.194 | 0.062 |
| AUROC (all) | 0.766 ± 0.046 | 0.753 ± 0.051 | 0.014 | 5/5 | 0.041 | 0.062 |
| AUROC@1 | 0.700 ± 0.058 | 0.672 ± 0.057 | 0.028 | 4/5 | 0.004 | 0.125 |
| Recall | 0.392 ± 0.132 | 0.357 ± 0.114 | 0.035 | 4/5 | 0.211 | 0.125 |
| FAR | 0.074 ± 0.064 | 0.077 ± 0.077 | -0.003 | 2/5 | 1.000 | 1.000 |
| Posts to alarm | 5.0 ± 2.6 | 5.9 ± 3.1 | -0.9 | 5/5 | 0.146 | 0.062 |
| ECE raw | 0.168 ± 0.030 | 0.165 ± 0.028 | 0.003 | 3/5 | 0.804 | 1.000 |
| ECE (τ) | 0.139 ± 0.029 | 0.140 ± 0.024 | -0.001 | 3/5 | 1.000 | 1.000 |


### Ablations of the SNN (one change each)

Each ablation changes one thing in the SNN; data, folds, seeds, training settings and the threshold rule are the same. Test users, mean ± SD over runs.

| Model | Change | Runs | F_lat | AUROC@1 | AUROC (all) | FAR | Posts to alarm | ECE raw | ECE (τ) | τ | Ops / post beyond the input layer | Synthetic check |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | none (the method) | 15 | 0.394 ± 0.160 | 0.700 ± 0.058 | 0.766 ± 0.046 | 0.074 ± 0.064 | 5.0 ± 2.6 | 0.168 ± 0.030 | 0.139 ± 0.029 | 2.68 ± 0.97 | 26,952 additions (measured) | – |
| A1 | non-spiking twin (sigmoid units instead of spikes) | 15 | 0.339 ± 0.143 | 0.697 ± 0.065 | 0.757 ± 0.056 | 0.077 ± 0.049 | 5.6 ± 2.0 | 0.171 ± 0.039 | 0.142 ± 0.027 | 2.69 ± 0.94 | 196,736 multiply-adds | – |
| A2 (1 layer) | one LIF layer instead of two | 15 | 0.259 ± 0.127 | 0.662 ± 0.058 | 0.715 ± 0.050 | 0.072 ± 0.058 | 7.5 ± 3.1 | 0.233 ± 0.035 | 0.131 ± 0.030 | 4.92 ± 2.72 | 9,749 additions (measured) | passed (AUROC gain +0.12) |
| A2 (no R) | no recurrence (R_l = 0) | 15 | 0.388 ± 0.155 | 0.682 ± 0.068 | 0.756 ± 0.053 | 0.067 ± 0.060 | 5.0 ± 2.6 | 0.157 ± 0.041 | 0.134 ± 0.031 | 2.42 ± 0.80 | 11,431 additions (measured) | **missed** (AUROC gain +0.10) |
| A3 (T=1) | 1 time step per post instead of 4 | 15 | 0.361 ± 0.151 | 0.604 ± 0.031 | 0.743 ± 0.050 | 0.077 ± 0.052 | 5.4 ± 2.3 | 0.154 ± 0.050 | 0.119 ± 0.036 | 1.97 ± 0.57 | 7,118 additions (measured) | passed (AUROC gain +0.28) |
| A3 (T=8) | 8 time steps per post instead of 4 | 15 | 0.336 ± 0.171 | 0.675 ± 0.056 | 0.745 ± 0.051 | 0.071 ± 0.060 | 5.8 ± 2.7 | 0.190 ± 0.050 | 0.141 ± 0.044 | 3.52 ± 1.46 | 53,039 additions (measured) | **missed** (AUROC gain +0.10; V does not drift) |
| A4 (γ=1) | output leak γ = 1 (no forgetting) | 15 | 0.319 ± 0.228 | 0.692 ± 0.057 | 0.759 ± 0.058 | 0.083 ± 0.065 | 8.1 ± 5.5 | 0.205 ± 0.033 | 0.154 ± 0.045 | 7.67 ± 5.21 | 26,123 additions (measured) | passed (AUROC gain +0.14) |
| A6 (roberta-base) | roberta-base encoder instead of MentalRoBERTa | 15 | 0.385 ± 0.170 | 0.693 ± 0.056 | 0.756 ± 0.043 | 0.072 ± 0.052 | 5.3 ± 2.8 | 0.167 ± 0.044 | 0.126 ± 0.031 | 3.51 ± 2.61 | 24,749 additions (measured) | passed (AUROC gain +0.13) |

Paired differences, Δ = ablation − SNN (mean over runs). In brackets: folds where the ablation is better (higher F_lat and AUROC; lower ECE and posts to alarm) / folds; exact signed-rank p over the paired runs / over the fold means.

| Ablation | Δ F_lat | Δ AUROC (all) | Δ AUROC@1 | Δ ECE raw | Δ Posts to alarm |
|---|---|---|---|---|---|
| A1 | -0.054 (1/5; p 0.095 / 0.188) | -0.009 (2/5; p 0.229 / 0.625) | -0.003 (2/5; p 0.639 / 0.812) | +0.002 (2/5; p 0.890 / 1.000) | +0.7 (1/5; p 0.080 / 0.438) |
| A2 (1 layer) | -0.134 (0/5; p 0.004 / 0.062) | -0.051 (0/5; p 0.000 / 0.062) | -0.038 (0/5; p 0.002 / 0.062) | +0.065 (0/5; p 0.000 / 0.062) | +2.5 (0/5; p 0.001 / 0.062) |
| A2 (no R) | -0.006 (2/5; p 0.934 / 0.812) | -0.010 (2/5; p 0.277 / 0.438) | -0.018 (1/5; p 0.107 / 0.188) | -0.011 (3/5; p 0.359 / 0.438) | +0.0 (2/5; p 1.000 / 1.000) |
| A3 (T=1) | -0.033 (2/5; p 0.599 / 0.812) | -0.024 (0/5; p 0.001 / 0.062) | -0.096 (0/5; p 0.000 / 0.062) | -0.014 (3/5; p 0.303 / 0.625) | +0.5 (1/5; p 0.367 / 0.625) |
| A3 (T=8) | -0.058 (1/5; p 0.055 / 0.188) | -0.021 (0/5; p 0.035 / 0.062) | -0.025 (0/5; p 0.004 / 0.062) | +0.021 (2/5; p 0.229 / 0.438) | +0.8 (0/5; p 0.090 / 0.125) |
| A4 (γ=1) | -0.075 (1/5; p 0.208 / 0.188) | -0.007 (1/5; p 0.762 / 0.312) | -0.009 (1/5; p 0.208 / 0.125) | +0.037 (1/5; p 0.002 / 0.125) | +3.1 (0/5; p 0.004 / 0.125) |
| A6 (roberta-base) | -0.009 (2/5; p 0.903 / 1.000) | -0.011 (1/5; p 0.229 / 0.188) | -0.007 (3/5; p 0.359 / 0.812) | -0.001 (2/5; p 0.720 / 1.000) | +0.3 (1/5; p 0.540 / 0.438) |

### False alarms and the α guarantee

The conformal threshold bounds the *expected* false-alarm rate of a new not-at-risk user by α; single runs can exceed it. The guarantee check compares each model's FAR with what the guarantee predicts for this number of calibration and test users (see *Metric definitions*). Here n₀ = 33 not-at-risk calibration users and m = 41, 42 not-at-risk test users per fold.

| Model | FAR | α | Expected FAR under the guarantee | Predicted SD per run | z | Consistent with the guarantee | Runs with FAR > α: observed / predicted |
|---|---|---|---|---|---|---|---|
| SNN | 0.074 ± 0.064 | 0.1 | 0.088 | 0.065 | -0.50 | yes | 20% / 32% |
| SNN-v1 | 0.074 ± 0.062 | 0.1 | 0.088 | 0.065 | -0.49 | yes | 33% / 32% |
| A1 | 0.077 ± 0.049 | 0.1 | 0.088 | 0.065 | -0.38 | yes | 33% / 32% |
| A2 (1 layer) | 0.072 ± 0.058 | 0.1 | 0.088 | 0.065 | -0.56 | yes | 27% / 32% |
| A2 (no R) | 0.067 ± 0.060 | 0.1 | 0.088 | 0.065 | -0.72 | yes | 20% / 32% |
| A3 (T=1) | 0.077 ± 0.052 | 0.1 | 0.088 | 0.065 | -0.38 | yes | 27% / 32% |
| A3 (T=8) | 0.071 ± 0.060 | 0.1 | 0.088 | 0.065 | -0.60 | yes | 33% / 32% |
| A4 (γ=1) | 0.083 ± 0.065 | 0.1 | 0.088 | 0.065 | -0.16 | yes | 27% / 32% |
| A6 (roberta-base) | 0.072 ± 0.052 | 0.1 | 0.088 | 0.065 | -0.55 | yes | 20% / 32% |
| B1 | 0.091 ± 0.141 | 0.1 | 0.088 | 0.065 | 0.10 | yes | 20% / 32% |
| B2 | 0.051 ± 0.027 | 0.1 | 0.088 | 0.065 | -1.27 | yes | 0% / 32% |
| B2-obl | 0.077 ± 0.059 | 0.1 | 0.088 | 0.065 | -0.38 | yes | 33% / 32% |
| B3 | 0.077 ± 0.077 | 0.1 | 0.088 | 0.065 | -0.39 | yes | 27% / 32% |

False alarms by the label of the not-at-risk user (C-SSRS: Indicator or Supportive; on KDD 2023 every not-at-risk user is Indicator) and by timeline length (posts), and the miss rate (1 − recall):

| Model | FAR Indicator | FAR Supportive | Miss rate | FAR by timeline length |
|---|---|---|---|---|
| SNN | 0.128 ± 0.122 | 0.025 ± 0.034 | 0.608 ± 0.132 | 1-3 posts: 0.009 ± 0.023; 4-15 posts: 0.086 ± 0.116; 16+ posts: 0.143 ± 0.097 |
| SNN-v1 | 0.128 ± 0.116 | 0.024 ± 0.034 | 0.606 ± 0.133 | 1-3 posts: 0.010 ± 0.027; 4-15 posts: 0.094 ± 0.115; 16+ posts: 0.138 ± 0.106 |
| A1 | 0.138 ± 0.075 | 0.021 ± 0.042 | 0.642 ± 0.126 | 1-3 posts: 0.000 ± 0.000; 4-15 posts: 0.079 ± 0.102; 16+ posts: 0.164 ± 0.091 |
| A2 (1 layer) | 0.105 ± 0.092 | 0.043 ± 0.040 | 0.694 ± 0.091 | 1-3 posts: 0.006 ± 0.022; 4-15 posts: 0.057 ± 0.082; 16+ posts: 0.169 ± 0.129 |
| A2 (no R) | 0.118 ± 0.103 | 0.021 ± 0.034 | 0.617 ± 0.120 | 1-3 posts: 0.010 ± 0.027; 4-15 posts: 0.100 ± 0.150; 16+ posts: 0.113 ± 0.080 |
| A3 (T=1) | 0.158 ± 0.103 | 0.003 ± 0.012 | 0.626 ± 0.127 | 1-3 posts: 0.005 ± 0.018; 4-15 posts: 0.096 ± 0.144; 16+ posts: 0.147 ± 0.076 |
| A3 (T=8) | 0.115 ± 0.109 | 0.031 ± 0.046 | 0.653 ± 0.143 | 1-3 posts: 0.013 ± 0.028; 4-15 posts: 0.061 ± 0.099; 16+ posts: 0.150 ± 0.112 |
| A4 (γ=1) | 0.138 ± 0.122 | 0.034 ± 0.041 | 0.625 ± 0.164 | 1-3 posts: 0.014 ± 0.030; 4-15 posts: 0.061 ± 0.111; 16+ posts: 0.187 ± 0.126 |
| A6 (roberta-base) | 0.128 ± 0.090 | 0.022 ± 0.029 | 0.612 ± 0.133 | 1-3 posts: 0.010 ± 0.027; 4-15 posts: 0.098 ± 0.127; 16+ posts: 0.127 ± 0.060 |
| B1 | 0.160 ± 0.233 | 0.027 ± 0.061 | 0.567 ± 0.084 | 1-3 posts: 0.081 ± 0.081; 4-15 posts: 0.147 ± 0.253; 16+ posts: 0.062 ± 0.138 |
| B2 | 0.094 ± 0.054 | 0.012 ± 0.021 | 0.770 ± 0.106 | 1-3 posts: 0.000 ± 0.000; 4-15 posts: 0.007 ± 0.019; 16+ posts: 0.148 ± 0.082 |
| B2-obl | 0.143 ± 0.097 | 0.018 ± 0.029 | 0.601 ± 0.138 | 1-3 posts: 0.005 ± 0.018; 4-15 posts: 0.103 ± 0.125; 16+ posts: 0.144 ± 0.096 |
| B3 | 0.131 ± 0.131 | 0.028 ± 0.038 | 0.643 ± 0.114 | 1-3 posts: 0.008 ± 0.030; 4-15 posts: 0.099 ± 0.141; 16+ posts: 0.146 ± 0.129 |

### Calibration

| Model | Runs | ECE raw | ECE (τ) | Brier raw | Brier (τ) | τ | θ̂ |
|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.168 ± 0.030 | 0.139 ± 0.029 | 0.216 ± 0.024 | 0.208 ± 0.013 | 2.68 ± 0.97 | 3.90 ± 3.23 |
| SNN-v1 | 15 | 0.171 ± 0.033 | 0.135 ± 0.032 | 0.219 ± 0.026 | 0.208 ± 0.013 | 2.79 ± 0.99 | 3.82 ± 3.08 |
| A1 | 15 | 0.171 ± 0.039 | 0.142 ± 0.027 | 0.221 ± 0.032 | 0.212 ± 0.016 | 2.69 ± 0.94 | 3.82 ± 2.08 |
| B1 | 5 | 0.121 ± 0.030 | 0.121 ± 0.029 | 0.189 ± 0.023 | 0.188 ± 0.024 | 0.94 ± 0.08 | 1.14 ± 0.35 |
| B2 | 15 | 0.142 ± 0.048 | 0.131 ± 0.041 | 0.214 ± 0.022 | 0.213 ± 0.018 | 1.53 ± 0.26 | 3.05 ± 1.71 |
| B2-obl | 15 | 0.107 ± 0.026 | 0.098 ± 0.028 | 0.193 ± 0.018 | 0.193 ± 0.018 | 1.08 ± 0.13 | 1.82 ± 0.56 |
| B3 | 15 | 0.165 ± 0.028 | 0.140 ± 0.024 | 0.221 ± 0.026 | 0.212 ± 0.016 | 2.37 ± 0.76 | 3.34 ± 2.36 |

### Spiking activity, cost and leaks

| Model | Runs | Firing L1 | Firing L2 | SynOps / post | Dense-equivalent MACs / post | Input-layer MACs / post (W₁x, shared) | γ | Half-life (posts or Δ0) | Half-life (days) | β̄ L1 | β̄ L2 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.178 ± 0.012 | 0.055 ± 0.009 | 26,952 ± 2,085 | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| SNN-v1 | 15 | 0.177 ± 0.012 | 0.055 ± 0.009 | 26,834 ± 2,086 | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A1 | 15 | 0.192 ± 0.007 | 0.111 ± 0.013 | – | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.001 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A2 (1 layer) | 15 | 0.148 ± 0.011 | – | 9,749 ± 703 | 65,664 ± 0 | 98,304 ± 0 | 0.898 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | – |
| A2 (no R) | 15 | 0.174 ± 0.009 | 0.045 ± 0.006 | 11,431 ± 583 | 65,664 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A3 (T=1) | 15 | 0.181 ± 0.014 | 0.072 ± 0.015 | 7,118 ± 675 | 49,280 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A3 (T=8) | 15 | 0.179 ± 0.006 | 0.046 ± 0.006 | 53,039 ± 2,029 | 393,344 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A4 (γ=1) | 15 | 0.174 ± 0.012 | 0.051 ± 0.009 | 26,123 ± 2,072 | 196,736 ± 0 | 98,304 ± 0 | 1.000 ± 0.000 | ∞ | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| A6 (roberta-base) | 15 | 0.165 ± 0.012 | 0.048 ± 0.006 | 24,749 ± 1,870 | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |
| B3 | 15 | 0.172 ± 0.010 | 0.052 ± 0.008 | 25,905 ± 1,599 | 196,736 ± 0 | 98,304 ± 0 | 0.899 ± 0.000 | 6.5 ± 0.0 | – | 0.900 ± 0.000 | 0.900 ± 0.000 |

### Training behaviour

| Model | Best epoch | Runs with best epoch ≤ 2 | Epochs run | Minutes / run | Notes |
|---|---|---|---|---|---|
| SNN | 1.4 (range 1–2) | 15/15 | 11.4 | 0.06 ± 0.00 |  |
| SNN-v1 | 1.4 (range 1–2) | 15/15 | 11.4 | 0.07 ± 0.00 |  |
| A1 | 1.7 (range 1–3) | 12/15 | 11.7 | 0.06 ± 0.00 |  |
| A2 (1 layer) | 2.1 (range 1–4) | 12/15 | 12.1 | 0.04 ± 0.00 |  |
| A2 (no R) | 1.3 (range 1–2) | 15/15 | 11.3 | 0.05 ± 0.00 |  |
| A3 (T=1) | 1.5 (range 1–2) | 15/15 | 11.5 | 0.02 ± 0.00 |  |
| A3 (T=8) | 1.5 (range 1–2) | 15/15 | 11.5 | 0.12 ± 0.01 |  |
| A4 (γ=1) | 1.6 (range 1–3) | 14/15 | 11.6 | 0.06 ± 0.01 |  |
| A6 (roberta-base) | 1.1 (range 1–2) | 15/15 | 11.1 | 0.06 ± 0.01 |  |
| B1 | – | – | – | 0.01 ± 0.00 | C chosen: 0.003, 0.001, 0.01, 0.003, 0.001 |
| B2 | 27.5 (range 16–51) | 0/15 | 37.5 | 0.12 ± 0.02 |  |
| B2-obl | 15.2 (range 8–30) | 0/15 | 25.2 | 0.07 ± 0.01 |  |
| B3 | 1.3 (range 1–2) | 15/15 | 11.3 | 0.08 ± 0.01 |  |

### Robustness: short timelines and post order (A7)

Reversed/shuffled: the same model reads every calibration and test timeline in another order (threshold recomputed). Small changes mean the score adds up evidence rather than using the order.

| Model | Runs | F_lat, K≥3 | FAR, K≥3 | AUROC, K≥3 | F_lat, untruncated | F_lat, reversed | F_lat, shuffled | AUROC, reversed | AUROC, shuffled |
|---|---|---|---|---|---|---|---|---|---|
| **SNN** | 15 | 0.435 ± 0.168 | 0.099 ± 0.086 | 0.772 ± 0.050 | 0.392 ± 0.155 | 0.388 ± 0.156 | 0.409 ± 0.166 | 0.769 ± 0.038 | 0.765 ± 0.041 |
| SNN-v1 | 15 | 0.444 ± 0.162 | 0.099 ± 0.086 | 0.768 ± 0.052 | 0.403 ± 0.155 | 0.376 ± 0.150 | 0.423 ± 0.169 | 0.766 ± 0.041 | 0.764 ± 0.042 |
| A1 | 15 | 0.389 ± 0.156 | 0.108 ± 0.072 | 0.763 ± 0.061 | 0.336 ± 0.137 | 0.294 ± 0.144 | 0.335 ± 0.138 | 0.758 ± 0.047 | 0.752 ± 0.050 |
| B1 | 5 | 0.581 ± 0.059 | 0.096 ± 0.164 | 0.755 ± 0.066 | 0.575 ± 0.067 | 0.398 ± 0.089 | 0.545 ± 0.092 | 0.775 ± 0.048 | 0.775 ± 0.048 |
| B2 | 15 | 0.131 ± 0.098 | 0.071 ± 0.038 | 0.732 ± 0.054 | 0.115 ± 0.096 | 0.114 ± 0.069 | 0.144 ± 0.152 | 0.745 ± 0.055 | 0.748 ± 0.052 |
| B2-obl | 15 | 0.446 ± 0.129 | 0.106 ± 0.086 | 0.754 ± 0.054 | 0.407 ± 0.138 | 0.368 ± 0.126 | 0.420 ± 0.156 | 0.763 ± 0.054 | 0.771 ± 0.046 |
| B3 | 15 | 0.378 ± 0.164 | 0.104 ± 0.099 | 0.766 ± 0.050 | 0.338 ± 0.157 | 0.343 ± 0.133 | 0.368 ± 0.146 | 0.757 ± 0.051 | 0.753 ± 0.047 |

### Figures

![recall_by_history](figures/cssrs/recall_by_history.png)  
`figures/cssrs/recall_by_history.png` (PDF next to it)

![score_growth](figures/cssrs/score_growth.png)  
`figures/cssrs/score_growth.png` (PDF next to it)

![reliability](figures/cssrs/reliability.png)  
`figures/cssrs/reliability.png` (PDF next to it)

![training_curves](figures/cssrs/training_curves.png)  
`figures/cssrs/training_curves.png` (PDF next to it)

![hypothesis_test](figures/cssrs/hypothesis_test.png)  
`figures/cssrs/hypothesis_test.png` (PDF next to it)

![ablations](figures/cssrs/ablations.png)  
`figures/cssrs/ablations.png` (PDF next to it)

## Metric definitions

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

## Notes and warnings

- None.

## Provenance

- Report built with Python 3.13.0, pandas 2.2.3, on macOS-26.3.1-arm64-arm-64bit-Mach-O.
- Per-run configuration (incl. PyTorch version and device) is in each run's `config.json`; per-user and per-post test predictions in `test_users.csv` and `test_posts.csv`.
- Regenerate: `python3 scripts/build_report.py` (add `--smoke` for smoke-test runs).
