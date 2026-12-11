# Contributions

What in this repository comes from elsewhere, and what I wrote or changed (guidelines §1.4). Everything not listed as
taken from another source is my own work, done this semester.

| Component | Origin | What I changed |
| --- | --- | --- |
| Post encoder (frozen) | Hugging Face `mental/mental-roberta-base` (MentalRoBERTa, Ji et al., LREC 2022) and `FacebookAI/roberta-base` (ablation A6), through the `transformers` library | Weights unmodified and frozen. Mine: mean pooling of the last-layer token vectors, 512-token chunking of long posts, per-fold z-scoring with fit-user statistics, the embedding cache |
| B2: SPRT-TANDEM | `github.com/Akinori-F-Ebihara/SPRT-TANDEM-PyTorch` @ commit `b97a011` (MIT License; notice reproduced in `b2_sprt_tandem.ipynb`) | Copied unchanged: the LSTM model, activation functions, window slicing, TANDEM and oblivious formulas, LSEL and multiplet losses (wired as their `B2BsqrtTANDEM`, with their default settings). Mine: a loader for user timelines of 1–292 posts (zero padding, masks in both losses and the scores, each user counted once), class weights in both losses, a one-sided alarm with the conformal threshold, the training protocol of the other models (batches of 16 users, early stopping), checks that the adapted losses equal the authors' functions |
| Conformal alarm threshold | Mine, following conformal risk control (Angelopoulos et al., ICLR 2024; reference code `aangelopoulos/conformal-risk` @ `3eff946`, not copied) | Applied to early risk detection through each user's peak score (Schirmer et al., 2026, calibrate an online alarm for unsafe LLM outputs the same way; I found their work only after mine was done, and cite it in the report); the check of the observed false-alarm rate against the guarantee's predicted mean and spread (beta-binomial) |
| Recurrent spiking network (Spiking SPRT) | Mine. The LIF dynamics with soft reset and the arctan surrogate gradient follow Fang et al. (ICCV 2021); the loss is the two-class LSEL of Miyagawa & Ebihara (ICML 2021) | Implemented from the equations: two recurrent LIF layers, state carried across posts, a leaky non-spiking output neuron that accumulates per-post evidence, LSEL after every post plus a per-post term, the operation counters (SynOps and dense-equivalent multiply-adds), the built-in model checks and the synthetic evidence-accumulation check |
| Ablations A1–A4, A6, A7, A8 | Mine (A1–A6 planned in the proposal; A7 post-order test and A8 time-aware leak added) | One change each, selected with `SNN_VARIANT`; every variant has its own results folder |
| B1: logistic regression on the running mean | Mine (scikit-learn `LogisticRegression`) | Trained on every prefix with the SNN's class-balanced weights, so it estimates the same log-likelihood ratio; L2 strength chosen on validation users |
| B3: SNN with last-post cross-entropy | Mine (the SNN notebook with another loss) | Class-balanced cross-entropy on the score after the last post, on full timelines |
| Data preparation | Mine: `scripts/prepare_data.py` (Reddit C-SSRS, Gaur et al. 2019, Zenodo 2667859, CC BY 4.0) and `scripts/prepare_kdd.py` (KDD 2023, Lee et al. 2023, from the authors on request) | One row per post, de-duplication and timestamp parsing (KDD 2023), pseudonymous user ids, the fixed label-stratified splits, documentation of the datasets' defects (truncated timelines and word substitutions in C-SSRS) |
| Evaluation | Mine. Metric definitions from eRisk (F_lat: Sadeque et al., WSDM 2018, as used by eRisk, Parapar et al., CLEF 2021) and Guo et al. (ICML 2017: ECE, temperature scaling) | Implemented from the definitions: F_lat, AUROC after k posts, false-alarm rate by group and timeline length, onset-relative metrics (KDD 2023), post-level AUROC, ECE and Brier at the decision point, exact paired Wilcoxon signed-rank test |
| Report, figures, scripts | Mine: `scripts/build_report.py`, `make_figures.py`, `make_paper_tables.py`, `run_all.sh`, `smoke_test.sh`, `make_synthetic_data.py`, `download_data.sh` | — |

Libraries used unmodified: PyTorch, Hugging Face `transformers`, NumPy, pandas, SciPy, scikit-learn, matplotlib,
Jupyter `nbconvert` (versions pinned in `requirements.txt`).

AI assistance is declared in `README.md` and in the report.
