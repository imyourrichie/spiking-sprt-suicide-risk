# Changes from the proposal

This file records every way the implementation differs from `Proposal.pdf` (Fall 2026), why each change was made, and
where it lives in the code. Section numbers (§) refer to the proposal unless marked "notebook §".

Last updated: 2026-12-10.

## Summary

The research question, model, loss, threshold rule, metrics and protocol are the ones in the proposal. The main
changes are:

1. **No timestamps in the data.** "Earlier" now means *after fewer posts*, and every time-related quantity is counted
   in posts. The planned follow-up with real time gaps needs a different dataset: [8] has no timestamps either.
2. **The post order is an assumption, not a fact,** so the evaluation now includes an order test (new ablation A7).
3. **The source file has defects** that the proposal did not know about: 28 timelines are cut off, and the text has
   words replaced by medical terms. Both are handled and reported.
4. **The evaluation is more specific** about short timelines, the probability that is calibrated, and false alarms
   by timeline length.
5. **Training findings:** the proposal's settings make the scores V too large and stop after 1–2 epochs. A regularized
   variant fixes the scale but detects worse, so the proposal's settings remain the default and the variant is an
   option. The learnable leaks (β, γ) do not move during training.
6. **Compute:** the SNN is cheap and runs faster on CPU than GPU; the 44 GPU-hour budget is far more than needed.
7. **Second dataset (v3, section 10).** The KDD 2023 Reddit timelines have timestamps and a suicide-risk label on
   every post, which makes the proposal's follow-up with real time gaps possible: earliness is also measured in days
   and relative to the onset of risk, and a new ablation A8 makes the output leak depend on the time between posts.
   All notebooks run on either dataset, and `report.md` collects every result.

## 1. Data (§5)

| Proposal | Implementation | Why | Where |
|---|---|---|---|
| Reddit C-SSRS, 500 users, 9,127 posts | Same data, reshaped from one row per user to one row per post (`data/posts.csv`) plus one row per user with the splits (`data/users.csv`) | The source stores each timeline as a list in one cell; one row per post is easier and safer to use | `scripts/prepare_data.py`, `data/README.md` |
| Data complete | **28 timelines are truncated**: the source field stops at 32,759 characters (a spreadsheet cell limit), so their last post is partial and later posts are missing (9 Supportive, 6 Indicator, 6 Ideation, 4 Behavior, 3 Attempt). Kept and flagged; metrics are also reported without them | Discovered when parsing. SASI [5] reports the same maximum of 292 posts, so it used the same truncated file; keeping the users preserves comparability | `timeline_truncated`, `post_truncated` columns; notebook §12 |
| "time-ordered [5]" | Treated as an **assumption**: SASI states the posts are chronological (oldest first), but the dataset's documentation does not, and the text could not confirm it (too few posts mention years or ages) | The early-detection premise depends on the order | Notebook header; order test below |
| Untimestamped, "time = post count" | Unchanged, and applied consistently: earliness, the latency penalty and the half-life of γ are all in posts | No timestamps exist | Notebook header |
| Follow-up with "real time gaps [8]" (§2 Scope) | **Not supported by [8]**: its files (checked: batch 1) contain post text and a risk label per post, but no timestamps. A timestamped source (e.g., the eRisk collections) would be needed | Checked the Zenodo record and files | — |
| Post text used as released | **Two word substitutions are undone** by default ("Hyperactive behavior" → "like", about 1,600 times; "Ventricular Dysfunction, Left" → "left"). Other substitutions (e.g., "Asthenia" for "week") are ambiguous and left as they are | The authors' medical entity normalization corrupted ordinary words. On validation users, undoing the two lowered the loss on every fold; on test it made **no measurable difference** (AUROC 0.766 vs 0.762, p = 0.39). Kept because it repairs corrupted text at no cost | `undo_substitutions` in the notebook configuration |
| 5 label-stratified folds; 60/20/20 fit/val/cal | Same, made **fixed and reproducible** (seed 2026): every fold has 100 test, 240 fit, 80 val and 80 cal users, with exactly 33 not-at-risk calibration users (the proposal's n₀ ≈ 33) | Every model and seed must see the same users for the paired comparison | `users.csv` columns `role_f0` … `role_f4` |
| Labels at user level | Unchanged. Noted: [8] labels every post, which would allow measuring the delay from the first at-risk post; not used | Possible extension | — |

## 2. Post encoder (§4, §10)

| Proposal | Implementation | Why |
|---|---|---|
| Frozen MentalRoBERTa, x_k ∈ ℝ⁷⁶⁸ | Unchanged. Pooling made explicit: **mean of all token vectors** of the last layer | The proposal did not specify the pooling |
| (not specified) | Posts longer than 512 tokens are **split into 512-token chunks** and the token vectors of all chunks are averaged | 166 posts exceed about 512 tokens |
| (not specified) | Embeddings are **z-scored per dimension** with the statistics of the fit users of each fold | RoBERTa vectors have a few very large dimensions; the LIF threshold ϑ = 1 needs inputs on a unit scale |
| Fallback to roberta-base if access is not granted (§9) | Not needed: access to MentalRoBERTa was granted. roberta-base remains ablation A6 | — |

## 3. Model and training (§4)

| Proposal | Implementation | Why |
|---|---|---|
| Recurrent LIF network, 2 layers, h = 128, T = 4, soft reset, arctan surrogate, state carried across posts | Unchanged. Details the proposal left open: spike when u ≥ ϑ; the gradient through the reset term is not detached; initial β = 0.9 | Needed for an implementation |
| γ < 1 "lets old evidence fade with a half-life of ln 2/(−ln γ) posts" | Same formula, read as **weighting by post position**: posts a minute apart and a year apart decay by the same factor | No time gaps exist |
| β and γ are learned | They are learnable, but **they stay at their initial values** in every configuration tried (training stops after a few epochs and their gradients are small and noisy). γ is therefore in practice a fixed hyperparameter (0.9: half-life 6.6 posts) | Observed in all runs. Learned time constants should not be claimed |
| LSEL with 1/M_c class weights | Same loss. Mini-batches use per-user weights w_c = N/(2M_c), an unbiased estimate of the full-set loss (verified numerically) | Batches of 16 users |
| "per-post cross-entropy of [1]", η ∈ {0, 0.1, 1} | Implemented as the class-balanced logistic loss on each post's evidence e_k; default η = 0.1 | Interpretation of [1] for this model |
| BPTT over full timelines | Training uses each timeline's **first 100 posts**; validation, calibration and test use full timelines | Timelines reach 292 posts (1,168 steps); only 13 users exceed 100 |
| Adam, lr 10⁻³, batch 16, ≤ 100 epochs, early stopping on validation loss | Unchanged as the default. Added: gradient-norm clipping at 1.0, patience of 10 epochs | Stability of long BPTT; the proposal did not give a patience |
| — | **New optional switches:** `input_dropout`, `weight_decay`, `lr_leak` (AdamW with separate parameter groups), and two **presets**: `proposal` (default) and `regularized` (lr 10⁻⁴, input dropout 0.5, initial γ 0.8) | See §6 of this file |
| — | **Built-in checks** run before training: surrogate gradient, output recursion, padding invariance, memory across posts, loss = proposal formula, conformal rule, latency penalty, and a synthetic task where the evidence must accumulate | Catch implementation errors early |

## 4. Alarm threshold and probabilities (§4)

| Proposal | Implementation | Why |
|---|---|---|
| Conformal risk control on n₀ ≈ 33 not-at-risk calibration users, α = 0.10 | Unchanged; θ̂ is the 31st-smallest of 33 peaks, as stated. If n₀ is too small for α, θ̂ = +∞ (never alarm) with a warning | Edge case |
| p̂_k = σ(V_k + log ρ/(1−ρ)) | Unchanged ("raw"). **Temperature-scaled** probabilities σ(V_k/τ + log ρ/(1−ρ)) are also reported for every run, with τ fitted on validation users | Part of ablation A5; needed because V turned out to be too large (τ ≈ 2.6–2.8) |

## 5. Evaluation (§6)

| Proposal | Implementation | Why |
|---|---|---|
| F_lat with pen(k), p = ln 3/7 | Unchanged (pen(8) = 0.5 verified); k counts posts, as in eRisk | — |
| Median posts to alarm | Also reported as a **fraction of the timeline** k/K | K ranges from 1 to 292 |
| AUROC after 1, 3, 5 and all posts | Reported two ways: users with fewer posts **carry their last score forward**, and on the **risk set** (users with at least k posts, count reported); plus AUROC of the peak score | 147 users have 3 or fewer posts |
| ECE (10 bins) and Brier | Computed on p̂ at the **decision point**: the alarm post, or the last post if never flagged; 10 equal-width bins on the positive-class probability | The proposal did not say which probability is calibrated |
| False-alarm rate vs α (overall, Indicator) | Also for Supportive users and **by timeline length** (1–3, 4–15, 16+ posts) | The peak score can only grow with K, so long timelines false-alarm more |
| All users | Also on users with **K ≥ 3** and on users **without truncated timelines** | 64 users have 1 post (no "when" decision); 28 timelines are truncated |
| Ablations A1–A6 | **Each is a variant with its own results folder** (`SNN_VARIANT`, run by `scripts/run_all.sh`): A1 `A1`; A2 as two one-change variants, `A2_1layer` (one LIF layer) and `A2_norec` (R_ℓ = 0); A3 as `A3_T1` and `A3_T8` (T = 4 is the main model); A4 `A4` (γ fixed at 1); A6 `A6` (`FacebookAI/roberta-base`, the current name of roberta-base). **A5 is not run as a separate variant**: two of its three readouts, σ(V) raw and temperature-scaled, are reported for every run; the output-firing-rate readout is not implemented, because the output neuron is non-spiking by design (V is the accumulated evidence that the threshold rule needs) and a firing-rate readout would need a spiking output layer with its own threshold rule | One change per ablation, as in the proposal; separate run tags avoid the overwritten-results problem of run 6 (section 8) |
| Synthetic check (notebook §7) before every protocol run | The main model must pass it; an **ablation's miss is a warning** and is saved (`synthetic_check.json`) and shown in `report.md` | An ablation may remove exactly what the check needs; its test results then show the cost |
| — | **New ablation A7, post order:** calibration and test timelines are read reversed and shuffled, θ̂ is recomputed the same way, and the metrics are compared | The order is an unverified assumption |
| SynOps as energy proxy | Defined precisely: spike-triggered additions through W_ℓ (ℓ ≥ 2), R_ℓ and the readout. Layer 1 receives a dense, real-valued input, counted separately as d·h multiply-adds per post. `report.md` also gives the **dense-equivalent count** of the same parts, T·h²·((L−1) + L·[recurrent]) + h multiply-adds (what the non-spiking twin computes), and notes that the frozen encoder costs far more than either | Layer 1's input is not spikes; the comparison with A1 needs both counts |
| False-alarm rate vs α | `report.md` also checks each model's FAR against what the guarantee predicts for its n₀ and test users: expected (k+1)/(n₀+1) with k = ⌊α(n₀+1) − 1⌋ (0.089 for n₀ = 44, 0.088 for n₀ = 33), beta-binomial spread per run, z over fold means | A mean FAR slightly above α (SNN on KDD 2023: 0.108) is within the expected spread (z = 0.75), which the bare "FAR ≤ α" column could not show |
| — | Every run saves per-user and per-post test predictions in a model-independent format | So baselines B1–B3 can be compared on the same files |

### Baselines (§6)

| Proposal | Implementation | Why | Where |
|---|---|---|---|
| B1: "logistic regression on the mean embedding of the posts so far, with temperature scaling" | Score s_k = linear function of the running mean of post vectors 1…k. **Trained on every prefix** of each fit user (first 100 posts) with weight w_c/K_i, which makes its loss exactly the SNN's class-balanced LSEL applied to s_k: both models estimate the same log-likelihood ratio and differ only in the model | The proposal does not say how B1 is trained; this choice makes the comparison isolate the model | `b1_logreg_baseline.ipynb` |
| (not specified) | L2 strength C chosen **per fold on validation users** by validation LSEL, from 1e-4 to 1 | Same criterion the SNN uses for early stopping; calibration and test users never used | `C_grid` |
| "same embeddings and threshold rule" | Same cached embeddings (same file), same z-scoring, same conformal threshold on peak scores, same prior + temperature scaling, same metrics and output files. The shared code is copied verbatim from the SNN notebook and checked: it reproduces all 600 metric values of the 15 SNN runs (max difference 2e-9) | Fair comparison | B1 notebook §2–4 |
| 5 folds × 3 seeds | B1 is deterministic, so **one run per fold**; it is compared with the SNN **by fold**, averaging the SNN's 3 seeds. With 5 folds a two-sided Wilcoxon test cannot go below p = 0.0625, so per-fold differences are the main evidence | Seeds do not apply to logistic regression | B1 notebook §9 |
| "paired Wilcoxon test" | Still Wilcoxon's signed-rank test, but **computed exactly** over all sign patterns, including when a fold's difference is zero or two differences tie | scipy switches to a normal approximation in those cases, which is wrong for 5 pairs (recall: approximate p = 0.285, exact 0.500) | B1 notebook §9 |
| B2: "SPRT-TANDEM with its LSTM, from the authors' code" (@ b97a011; "post-sequence loader; one-sided alarm") | The authors' LSTM, activation functions, window slicing, TANDEM formula, LSEL and multiplet losses are **copied verbatim** (MIT License, notice included) and wired as their `B2BsqrtTANDEM`, without their threshold/SAT-curve code. **Their default settings**: Markov order N = 5, LSTM width 64, B2Bsqrt, trainable position encoding, loss weights 0.6 / 0.3, AdamW, learning rate 1e-4, no weight decay. Only their code is used, not their data | As planned | `b2_sprt_tandem.ipynb` |
| (B2 adaptation) their code needs one fixed sequence length | Batches padded with zeros; padded posts masked out of both losses and the scores; each user counts once in each loss. Exact because the model only looks backwards in time (checked: padding does not change scores) | Our timelines have 1 to 292 posts | B2 notebook §5 |
| (B2 adaptation) their losses have no class weights | The SNN's class weights w_c = N/(2M_c) in both losses. With equal lengths and no weights, the adapted losses equal the authors' functions exactly (checked) | LSEL's guarantee and the TANDEM formula assume balanced classes; 59% of our users are at risk | B2 notebook §5 |
| (B2) their training: batch 150, 10 epochs | The SNN's protocol: batches of 16 users, up to 100 epochs, early stopping on validation loss (patience 10), first 100 posts | One protocol for all models; batches of 150 would give only 2 updates per epoch on 240 training users | B2 notebook §6 |
| (B2) tuning budget (§7: "20 trials × 2 models") | **Not tuned**: the authors' default settings are used | Keeps B2 as the authors ship it. Tuning can be added later, on validation users only | — |
| B3: "the same SNN trained on full timelines with cross-entropy" | The SNN with the same settings (preset `proposal`), trained with **class-balanced cross-entropy on the score after each user's last post** instead of LSEL after every post, on **full timelines** (no 100-post crop); early stopping on the same loss. Same threshold rule and metrics | The proposal names the loss and the full timelines but not the details; class weights keep it comparable with the SNN | `b3_snn_full_timeline_ce.ipynb` |

## 6. Training findings and the two presets (new)

**After the first full run** (proposal settings, raw text):
- every run early-stopped at epoch 1–2, and the best validation loss (0.766) was no better than always predicting V = 0 (0.762);
- training longer, validation AUROC peaks at epoch 2 while the mean |V| grows 25× by epoch 20: V is not on the scale of a log-likelihood ratio;
- the threshold θ̂ varied from 0.6 to 11 across runs;
- a logistic regression on each user's mean post vector reaches about the same validation AUROC (≈ 0.76) as the SNN, so ranking is limited by the frozen embeddings.

**Changes tried on validation users only** (20 candidate settings, 5 folds; scored by validation loss and AUROC): a lower learning rate was the main lever, with input dropout and a smaller initial γ adding a little (validation loss 0.690 → 0.613, temperature τ 2.6 → 1.3). Weight decay, a faster learning rate for the leaks, T = 8, other η values, no recurrence and h = 64 gave no gain; γ fixed at 1 (A4) was much worse.

**Test results** (5 folds × 3 seeds each, mean ± SD over runs):

| | v1: proposal settings, raw text | regularized settings, repaired text | **default: proposal settings, repaired text** |
|---|---|---|---|
| F_lat | 0.401 ± 0.157 | 0.328 ± 0.156 | **0.394 ± 0.160** |
| AUROC after 1 post / all posts | 0.694 / 0.762 | 0.676 / 0.743 | **0.700 / 0.766** |
| Median posts to alarm | 4.8 | 5.7 | 5.0 |
| False-alarm rate (α = 0.10) | 0.074 | 0.063 | 0.074 |
| ECE, raw / temperature-scaled | 0.171 / 0.135 | 0.129 / 0.118 | 0.168 / 0.139 |
| Temperature τ | 2.8 | 1.3 | 2.7 |

The first and last columns are the project's own runs (PyTorch 2.14; `runs/main`, `runs/main_proposal`) and are the
reference results. The regularized column comes from a separate environment (PyTorch 2.6).

**Decision:** the default keeps the **proposal's training settings** with the **repaired text**. The regularized settings
improve raw calibration but detect later and less; temperature scaling recovers most of that calibration for the
proposal settings. The default and v1 are statistically indistinguishable on every test metric (paired p ≥ 0.06).
**No change improved detection**; better post representations (another encoder or pooling, or fine-tuning) are the
lever, which the proposal already leaves to the follow-up paper.

**Reproducibility note:** the same configuration run under PyTorch 2.6 and 2.14 differs by up to about 0.01 in F_lat,
AUROC and ECE, which is as large as the effect of the text repair. Compare configurations only within one environment.

## 7. Compute (§7)

| Proposal | Measured | Consequence |
|---|---|---|
| 0.063 GPU-h (~4 min) per run, 44 GPU-h budget | SNN: about 0.3 s per training epoch on a laptop CPU; one run takes 15–45 s; all 15 runs about 2–4 min. Encoding all posts once: about 2.5–5 min on CPU | The whole study fits in a few CPU-hours |
| GPU cluster | The SNN is **slower on GPU** (9× slower on Apple MPS): each step is many tiny operations, so GPU launch overhead dominates. A GPU only speeds up the one-time encoding | Train on CPU, several runs in parallel with one thread each |
| "checkpoint each epoch" (housekeeping) | Checkpoints (`best.pt`, `last.pt`) are written **once per run**; every output file is written through a temporary file and a rename, with retries, and a failed write warns instead of stopping the experiment. A run takes seconds, so a crash now costs one run: **`resume=True`** (or `SNN_RESUME=1`) reuses finished runs with the same configuration | Rewriting `last.pt` every epoch inside the OneDrive-synced project folder collided with the sync client and crashed the protocol at fold 4, seed 2 (OneDrive left a conflict copy `last.pt 2.pt`) |

## 8. Use of the test set

Test users were evaluated in the runs below (runs 1–4 and 7: all 5 folds × 3 seeds; run 5: 5 folds, deterministic):

1. 2026-11-10: proposal settings, raw text (the first full run, `runs/main`; PyTorch 2.14).
2. 2026-11-10: regularized settings, repaired text, chosen beforehand on validation users (separate environment,
   PyTorch 2.6).
3. 2026-11-10: proposal settings, repaired text, fixed beforehand as the default (separate environment, PyTorch 2.6).
4. 2026-11-10: the same default configuration in the project environment (`runs/main_proposal`; PyTorch 2.14). It
   stopped at 14 of 15 runs because of the OneDrive write error (section 7) and was completed with `resume`, which
   reused the 14 finished runs and trained only fold 4, seed 2. **These are the reference results for the default.**
5. 2026-11-10: baseline B1 (`runs/b1_logreg`), a planned comparison.
6. 2026-11-10: ablation A1, the non-spiking twin (`runs/A1_nonspiking`), a planned comparison. It was run from a copy
   of the SNN notebook (`A1.ipynb`) with only `spiking = False` changed, so it kept the run tag `main_proposal` and
   **overwrote the SNN's results in `runs/main_proposal`**. Its results were moved to `runs/A1_nonspiking` (their
   `config.json` files still record the run tag `main_proposal`). B1's comparison had read the SNN results before
   they were overwritten, so it is unaffected.
7. 2026-11-10: the SNN default re-run in the project environment to restore `runs/main_proposal`. It reproduced
   run 4 exactly (F_lat 0.394, AUROC 0.766), as expected from a deterministic run.
8. 2026-11-11: baseline B2 with the authors' default settings (`runs/B2_sprt_tandem`), a planned comparison.
9. 2026-11-11: baseline B3 (`runs/B3_final_ce_proposal`), a planned comparison.

Runs 5–9 compare fixed configurations and select nothing, so they do not add test-set selection.

**B2 follow-up (validation users only, no test users):** B2's poor test result led to a diagnosis (its score grows
without limit on long timelines, see below). The authors' "oblivious" option was then compared with the default on
validation users only (5 folds, seed 0; threshold set from the validation not-at-risk users). If B2 is re-run with
that option, it counts as a variant chosen on validation, prompted by a test result; report both B2 versions.

10. 2026-11-11: B2 with the authors' oblivious option (`runs/B2_sprt_tandem_oblivious`), chosen on validation as
    above. Its test results match what validation predicted (F_lat 0.407 on test vs. 0.396 on validation; alarms at
    post 4.4 vs. 4.8), so the choice did not depend on test noise. The default B2 results are kept and reported too.
11. 2026-12-09: the SNN default on **KDD 2023** (`runs_kdd2023/main_proposal`, 5 folds × 3 seeds; PyTorch 2.14,
    CPU), a planned comparison with the configuration fixed on C-SSRS; nothing was chosen on it. F_lat 0.299 ± 0.096,
    AUROC (all posts) 0.692 ± 0.058, FAR 0.108 ± 0.069 (α = 0.10), F_lat from onset 0.368. The run script stopped
    after this notebook (log file in the OneDrive folder, see the change log), so the other KDD 2023 models had not
    run yet; this run's results are complete.
12. 2026-12-09: A1, the non-spiking twin, on KDD 2023 (`runs_kdd2023/A1_nonspiking`, 15 runs). F_lat 0.272 ± 0.093,
    AUROC 0.675, FAR 0.091. The synthetic check warned as expected (AUROC gain 0.092 vs. 0.10, see the change log).
13. 2026-12-09: A8, the time-aware output leak, on KDD 2023 (`runs_kdd2023/A8_timeleak`, 15 runs; first and only run
    of this ablation, specified before any KDD 2023 result). F_lat 0.276 ± 0.096, AUROC 0.674, FAR 0.090.
14. 2026-12-09: B1 on KDD 2023 (`runs_kdd2023/b1_logreg`, 5 folds, deterministic). F_lat 0.374 ± 0.089, AUROC 0.703,
    FAR 0.069.
15. 2026-12-09: B2, oblivious, on KDD 2023 (`runs_kdd2023/B2_sprt_tandem_oblivious`, 15 runs). F_lat 0.328 ± 0.046,
    AUROC 0.707, FAR 0.081.
16. 2026-12-09: B2, authors' defaults, on KDD 2023 (`runs_kdd2023/B2_sprt_tandem`, 15 runs). F_lat 0.199 ± 0.062,
    AUROC 0.710, FAR 0.103.
17. 2026-12-09: B3 on KDD 2023 (`runs_kdd2023/B3_final_ce_proposal`, 15 runs). F_lat 0.320 ± 0.080, AUROC 0.705,
    FAR 0.075.

Runs 12–17 were started with `FROM=A1 scripts/run_all.sh` after run 11 and finished without errors. All are planned
comparisons with configurations fixed before any KDD 2023 result, so they add no test-set selection. On KDD 2023 the
proposal's rule is **not met** against B2 (either version) or A1, as on C-SSRS: the SNN beats default B2 on F_lat by
more than one SD (0.101 vs. 0.096) but not on raw ECE. Full tables: `report.md`.

Ablations A2–A6 (planned in the proposal, §6; one change each, configurations fixed in advance, 5 folds × 3 seeds,
PyTorch 2.14, CPU), each run once per dataset on 2026-12-09:

18. A2, one LIF layer, on KDD 2023 (`runs_kdd2023/A2_1layer`). F_lat 0.242 ± 0.088, AUROC 0.673, FAR 0.063.
19. A2, no recurrence, on KDD 2023 (`runs_kdd2023/A2_norec`). F_lat 0.318 ± 0.070, AUROC 0.689, FAR 0.070.
20. A3, T = 1, on KDD 2023 (`runs_kdd2023/A3_T1`). F_lat 0.250 ± 0.079, AUROC 0.659, FAR 0.092.
21. A3, T = 8, on KDD 2023 (`runs_kdd2023/A3_T8`). F_lat 0.311 ± 0.108, AUROC 0.685, FAR 0.088.
22. A4, γ = 1, on KDD 2023 (`runs_kdd2023/A4_gamma1`). F_lat 0.258 ± 0.089, AUROC 0.677, FAR 0.087.
23. A6, roberta-base, on KDD 2023 (`runs_kdd2023/A6_robertabase`). F_lat 0.277 ± 0.052, AUROC 0.676, FAR 0.081.
24. A2, one LIF layer, on C-SSRS (`runs/A2_1layer`). F_lat 0.259 ± 0.127, AUROC 0.715, FAR 0.072.
25. A2, no recurrence, on C-SSRS (`runs/A2_norec`). F_lat 0.388 ± 0.155, AUROC 0.756, FAR 0.067.
26. A3, T = 1, on C-SSRS (`runs/A3_T1`). F_lat 0.361 ± 0.151, AUROC 0.743, FAR 0.077.
27. A3, T = 8, on C-SSRS (`runs/A3_T8`). F_lat 0.336 ± 0.171, AUROC 0.745, FAR 0.071.
28. A4, γ = 1, on C-SSRS (`runs/A4_gamma1`). F_lat 0.319 ± 0.228, AUROC 0.759, FAR 0.083; alarms at post 8.1
    vs. the SNN's 5.0, as validation had shown before (section 8, B2 notes).
29. A6, roberta-base, on C-SSRS (`runs/A6_robertabase`). F_lat 0.385 ± 0.170, AUROC 0.756, FAR 0.072.

Runs 18–29 were started with `ONLY="A2_1layer A2_norec A3_T1 A3_T8 A4 A6" scripts/run_all.sh` for each dataset
and finished without errors. They select nothing, so they add no test-set selection. **Synthetic check** (synthetic
users, the same outcome on both datasets): A2 (no recurrence) missed the AUROC-gain margin narrowly (0.100, required
> 0.10) and A3 (T = 8) missed it (0.097) and the drift check; both are recorded in `synthetic_check.json` and the
report, and their real-data runs are kept. **Findings:** on C-SSRS every ablation has a lower F_lat than the SNN; one
layer is worse in 5 of 5 folds on F_lat (−0.134), AUROC, AUROC after 1 post, raw ECE and posts to alarm, and both T
changes lower AUROC in 5 of 5 folds. On KDD 2023 no ablation differs from the SNN at fold level (the smallest
fold-level p is 0.0625 by design); A2 (no recurrence) and A3 (T = 8) have slightly higher F_lat (+0.019, +0.012),
within noise. All models' FAR is consistent with the α guarantee on both datasets (|z| < 1.645).

Choosing the default after seeing runs 1 and 2 is a mild form of test-set selection. It is defensible because the
proposal settings were fixed before any results, but **the configuration is now frozen**: further choices must be made
on validation users only, and no more configurations should be compared on test before the baselines are run.

Run 2 can be reproduced in the project environment with `PRESET = "regularized"` (`runs/main_regularized/`).

### Results so far (test, mean ± SD over runs)

| | SNN (default) | A1: non-spiking twin | B1: logistic regression | B2: SPRT-TANDEM (authors' defaults) | B2: SPRT-TANDEM, oblivious | B3: SNN, last-post cross-entropy |
|---|---|---|---|---|---|---|
| F_lat | 0.394 ± 0.160 | 0.339 ± 0.143 | **0.575 ± 0.071** | 0.114 ± 0.092 | 0.407 ± 0.141 | 0.340 ± 0.160 |
| AUROC after 1 post / all posts | 0.700 / 0.766 | 0.697 / 0.757 | 0.713 / 0.775 | 0.712 / 0.748 | 0.713 / 0.774 | 0.672 / 0.753 |
| Median posts to alarm (true positives) | 5.0 | 5.6 | **1.0** | 13.5 | 4.4 | 5.9 |
| Correct alarms at post 1 | 4% | 0% | 82% | 0% | 4% | 5% |
| False-alarm rate (α = 0.10): mean, range over folds | 0.074, 0.02–0.17 | 0.077, 0.02–0.13 | 0.091, **0.00–0.33** | 0.051, 0.02–0.08 | 0.077, 0.02–0.15 | 0.077, 0.03–0.20 |
| ECE raw / temperature-scaled | 0.168 / 0.139 | 0.171 / 0.142 | 0.121 / 0.121 | 0.142 / 0.131 | **0.107 / 0.098** | 0.165 / 0.140 |
| Operations per post beyond the shared input layer | 27k spike-triggered additions | 197k multiply-adds | 0.8k additions + 0.8k multiply-adds | 1.3M multiply-adds (each post is re-read in 6 windows) | 1.3M multiply-adds | 26k spike-triggered additions |

- **SNN vs. A1 (half of the proposal's test):** the SNN is slightly better on F_lat (+0.054, 4 of 5 folds) and
  equal on AUROC and calibration. No difference exceeds one across-run SD, so the proposal's pass/fail rule is
  **not met against A1**. The SNN needs about 7× fewer operations than its twin.
- **B1:** better on F_lat in all 5 folds and better calibrated. It alarms almost always on the first post, where the
  latency penalty is zero, while the SNN's score starts small and grows over posts. Its advantage is on short
  timelines (recall for users with one post: B1 0.40, SNN 0.01); the SNN catches more users with 16+ posts
  (0.56 vs 0.41). Checked: the first post in each list is not more informative than the others (single-post AUROC
  0.66 at positions 1, 3, 4 and 5), so this is not a data artefact.
- **B1's false alarms are less stable across folds.** In fold 1 it flagged 14 of 42 not-at-risk test users (11 of
  them Indicator users, 12 at the first post); the SNN also flagged 9 of the same users. The guarantee holds on
  average, but with 33 calibration users a single fold can be far from α.
- **B3 (does training after every post help?):** yes, modestly. The SNN beats B3 on F_lat in all 5 folds (+0.054)
  and ranks earlier posts better (AUROC after 1 post +0.028, p = 0.004 over 15 runs; after all posts +0.014,
  p = 0.04). Calibration is the same. This supports the proposal's choice of LSEL after every post.
- **B2 with the authors' defaults ranks well early but alarms late.** Its AUROC after 1 to 10 posts matches the
  SNN's, but its score (the TANDEM sum) has no forgetting and grows with every post: typical size 0.5 at post 1,
  9 at post 100, 64 at post 200 (SNN: 3 to 4). A few long timelines then set a high threshold (1.3 to 7.8), which
  short timelines rarely reach (recall 0% for 1 post, 4% for 2–3). Not an implementation error: the scores
  separate the classes correctly and the adapter checks pass. It mirrors ablation A4 (the SNN without forgetting,
  much worse on validation).
- **Proposal rule against B2 (defaults):** the SNN beats B2 on F_lat by more than one SD (0.280 > 0.160) but not on
  ECE (B2 is better calibrated, 0.142 vs. 0.168), so the rule is not met against B2 either.
- **B2 variants on validation users** (5 folds, seed 0): the authors' "oblivious" score (ICML 2021, uses only the
  latest window, so it stays bounded) raises validation F_lat from 0.167 to 0.396 and brings alarms from post
  11.8 to 4.8; validation loss also prefers it (0.545 vs. 0.552). A shorter TANDEM window (N = 2) helps less (0.313).
- **Oblivious B2 on test** (run 10) matches the SNN on detection (F_lat 0.407 vs. 0.394; SNN better in 2 of 5 folds)
  and is the best-calibrated model (ECE 0.107 vs. 0.168; better in all 5 folds). The proposal's rule is therefore
  not met against either B2 version, as it is not met against A1. B1 still has the highest F_lat, ahead of oblivious
  B2 in all 5 folds.

## 9. Not done yet

- In the report, present both B2 versions and how the oblivious one was chosen (section 8).
- A5's output-firing-rate readout: not implemented (reason in section 5).
- Ablations A2–A4 and A6: done on both datasets (section 8, runs 18–29). A7 runs inside every protocol run.

## 10. Second dataset: KDD 2023 (v3)

The proposal's follow-up with real time gaps (§2 *Scope*; not possible with [8], section 1) is now possible: the KDD
2023 file `KDD2023_dataset/2301292000_bf_sliding.json` has a timestamp and a suicide-risk label (`cur_su_y`, 0–3 =
Indicator, Ideation, Behavior, Attempt) for every post. All notebooks run on either dataset (`SNN_DATASET`, default
`kdd2023`). The C-SSRS results in `runs/` are unchanged, and the executed C-SSRS notebooks are archived in
`archive/cssrs_executed/`.

| C-SSRS setup | KDD 2023 | Why | Where |
|---|---|---|---|
| Reddit C-SSRS, 500 users, 9,127 posts | 7,592 source rows → **7,506 posts of 818 users** after removing 86 duplicates. Only `id`, `author`, `created_utc`, `cur_su_y` and `body_pre` are used | Second dataset with timestamps and post-level labels | `scripts/prepare_kdd.py`, `data_kdd2023/README.md` |
| User-level labels | User label = the user's most severe post label; **at risk = any post at Ideation or above ("ever at risk")**: 543 users (66.4%; C-SSRS 58.6%). The 4-level scale is C-SSRS without Supportive, so the binary split is the same | Keeps the proposal's user-level sequential task; the score is still trained on the user label after every post | same |
| — | **Duplicates:** 86 posts appear twice, once per timestamp format (same instant, same text); 5 pairs disagree on the label, and the more severe label is kept (this makes one more user at risk) | Conservative for a risk task | same |
| Post order assumed ("time-ordered [5]") | Posts **sorted by timestamp** (ties by post id). The order is known here, so A7 measures sensitivity to order rather than testing an assumption | Timestamps exist | same |
| — | Two timestamp formats in the source ("YYYY-MM-DD H:MM:SS", UTC, and epoch milliseconds), both parsed to UTC; checked equal on the duplicates | — | same |
| User names in the data | **Pseudonymous ids** (`kdd-0000` …, in sorted order of the Reddit name); no names in any output file | Privacy | same |
| — | **Not used:** subreddit, bipolar labels (`cur_bp_y`), precomputed embeddings | The subreddit would leak the label (r/SuicideWatch posts are mostly at risk); the same frozen encoder as on C-SSRS keeps the datasets comparable | — |
| Fixed splits (seed 2026) | Same procedure and seed: 5 label-stratified folds of 163–164 test users; per fold 393 fit / 131 val / 130–131 cal; **n₀ = 44** not-at-risk calibration users in every fold | — | `data_kdd2023/users.csv` |
| p = ln 3/7: pen(8) = 0.5 at the median timeline | **p = ln 3/6**: pen(7) = 0.5 at KDD 2023's median timeline of 7 posts | The same rule (the penalty is 0.5 at the median timeline) | `DATASETS` in the configuration cells |
| FAR by length 1–3, 4–15, 16+ | 1–3, 4–10, 11+ | Timelines have 1–30 posts | same |
| Word-substitution repair on by default | C-SSRS only | The KDD text does not have the substitutions | `undo_substitutions` |
| Earliness in posts | Also **relative to the onset** (the first at-risk post): F_lat with the delay counted from the onset, the share of at-risk users flagged at or before onset, recall *before* onset (users whose first post is not yet at risk), lead time in posts and days, days from the first post to an alarm. Recall by risk level (both datasets) | Post labels and timestamps make these measurable (the extension noted in section 1) | `onset_columns`, `onset_metrics` in the metrics cell |
| γ is a leak per post | **New ablation A8:** the output neuron leaks per median gap Δ₀ instead of per post, V_k = γ^(Δt_k/Δ₀) V_{k−1} + e_k (Δ₀ = median gap between a user's posts, ≈ 13 days, computed from timestamps only). The LIF layers keep their per-step leak | Tests the limitation that a per-post leak treats a gap of a minute and a year alike | `time_leak`, `A8_time_leak.ipynb` |
| Hyperparameters | **Unchanged** (proposal preset; B2 with the authors' defaults); no tuning on KDD 2023 | The configuration was frozen on 2026-11-10; any later choice must use validation users only | — |
| — | One notebook per model with switches: `SNN_VARIANT` (main, A1, A8; `A1.ipynb` and `A8_time_leak.ipynb` are copies with another default) and `B2_VARIANT` (oblivious, default). Smoke runs are tagged `smoke_*` | Avoids the overwritten-results problem of run 6 (section 8) | notebooks |
| — | **`report.md`**: every notebook rebuilds it from all saved runs of all models and both datasets | One source for the paper's numbers | `scripts/build_report.py`, `scripts/make_figures.py` |

**Caveats for the write-up.**
- **Risk is often visible from the first post:** 180 of the 543 at-risk users (33%) are at risk in their first post,
  so for them no alarm can come before the onset. The onset metrics and the "recall before onset" subset separate
  these users.
- **The label comes from the posts the model reads:** "ever at risk" detection is partly post-level detection. The
  report's post-level AUROC shows how closely the per-post score follows the post labels; "recall before onset"
  should be read against the false-alarm rate (an early alarm can be luck).
- **Who the negatives are:** never-at-risk users have only Indicator posts (no Supportive class) and come mostly from
  bipolar subreddits, while many at-risk posts come from r/SuicideWatch, so the text may carry a community's style as
  well as risk.
- **Not comparable with the KDD 2023 paper's numbers:** that work predicts post-level labels with a multitask model;
  here the task is the proposal's user-level early detection with a false-alarm guarantee.

**Test set.** All seven models were evaluated on KDD 2023 test users on 2026-12-09 (section 8, runs 11–17), each
once, with configurations fixed in advance; the six A2–A6 ablations followed the same day (runs 18–23).

## Change log

| Date | Change |
|---|---|
| 2026-11-09 | Data review: found the truncated timelines, the word substitutions, the missing timestamps (also in [8]) and the unverified post order. Reshaped the data to one row per post with fixed splits. |
| 2026-11-09 | Notebook implemented with the adaptations in sections 1–5; smoke-tested on a subset. |
| 2026-11-09 | Compute measured: CPU recommended for the SNN. Data loading now explains when the kernel runs on another machine (e.g., a Colab runtime). |
| 2026-11-10 | First full run (proposal settings). Assessment of training problems (section 6). |
| 2026-11-10 | Added regularization switches, the two presets, the repaired text by default, and a validation-only comparison cell. Default kept at the proposal's training settings after the test results in section 6. |
| 2026-11-10 | The default's protocol run crashed at fold 4, seed 2: rewriting `last.pt` every epoch inside the OneDrive folder collided with the sync client. The summary cells then showed and saved the previous run's numbers, because a variable left in the kernel from the first run was reused. Fixed: checkpoints once per run, all files written atomically with retries, `resume` option, summary read from disk with a check for missing runs, warning when outputs go to a cloud-synced folder. The run was completed with `resume`. |
| 2026-11-10 | Correction: in the project environment the repaired text does not measurably change test results (AUROC 0.766 vs 0.762, p = 0.39). The earlier "+0.007, p ≈ 0.03" came from a PyTorch 2.6 run and is within the difference between PyTorch versions. Reference numbers in section 6 updated to the project run. |
| 2026-11-10 | B1 baseline notebook created (`b1_logreg_baseline.ipynb`): prefix-trained logistic regression with the SNN's loss weighting, C chosen on validation, shared evaluation code verified against the SNN's saved results. Smoke-tested only. |
| 2026-11-10 | B1 and A1 run on the full data. A1 (from `A1.ipynb`) overwrote the SNN's results folder; its results were moved to `runs/A1_nonspiking` and the SNN default was re-run, reproducing its results exactly. A1's synthetic check failed narrowly (AUROC gain 0.092 against the required 0.10); its mean V still rises for at-risk and falls for other users, so the check's margin is too strict for the twin. Comparison of SNN, A1 and B1 added to section 8. |
| 2026-11-11 | B1's comparison cell warned "Sample size too small for normal approximation": in 2 of 5 folds the SNN and B1 had the same recall, and scipy's Wilcoxon then fell back to an approximation. Replaced by an exact signed-rank test; only recall's p-value changes (0.285 → 0.500). Verified by re-running B1 into a scratch folder: B1's results are identical. Results and insights written up in the experiment results update document. |
| 2026-11-11 | B2 notebook created from the SPRT-TANDEM code at b97a011 (only the needed code files, about 180 KB, downloaded; none of the authors' data), with the adaptations in the Baselines table. B3 notebook created from the SNN notebook with the last-post cross-entropy loss on full timelines. Both smoke-tested; B2's adapted losses checked equal to the authors' functions. |
| 2026-11-11 | B2 and B3 run on the full data (test-set runs 8 and 9). Diagnosed B2's late alarms: its score grows without limit on long timelines. Compared B2 variants on validation users only; the authors' oblivious option is clearly better there. Results added to section 8. |
| 2026-11-11 | B2 re-run with the oblivious option under its own run tag (test-set run 10); results consistent with validation. Experiment results document updated to cover all six models (SNN, A1, B1, both B2 versions, B3). |
| 2026-12-09 | Second dataset, KDD 2023 (v3, section 10): `scripts/prepare_kdd.py` (time order, de-duplication, pseudonymous ids, post and onset labels); all notebooks switchable between the datasets (`SNN_DATASET`), with onset-relative and time-based metrics, recall by risk level, the new ablation A8 (time-aware output leak; `A8_time_leak.ipynb`), `SNN_VARIANT` and `B2_VARIANT` switches and `smoke_*` run tags; `report.md` rebuilt by every notebook (`scripts/build_report.py`, figures generalized in `scripts/make_figures.py`, `scripts/run_all.sh`). Executed C-SSRS notebooks archived in `archive/cssrs_executed/`. The synthetic check now only warns when the non-spiking twin (A1) misses the AUROC-gain margin (its known 0.092 vs. 0.10, see 2026-11-10), so A1 runs end to end; the check that V drifts the right way stays strict, and the spiking models still must pass the margin. Smoke-tested on made-up data only; no KDD 2023 test-set run yet. |
| 2026-12-09 | First KDD 2023 run with `scripts/run_all.sh`: the SNN notebook finished (test-set run 11), then the script stopped: its log file was in the OneDrive folder, the write of nbconvert's final message failed, and the script stops on any error. `run_all.sh` now says to keep the log outside OneDrive and has `FROM=<step>` to resume at a later notebook. |
| 2026-12-09 | Resumed with `FROM=A1` (log in the home folder): A1, A8, B1, both B2 versions and B3 ran on KDD 2023 without errors (test-set runs 12–17); `report.md` rebuilt with all 14 model results across both datasets. |
| 2026-12-09 | Ablations A2 (`A2_1layer`, `A2_norec`), A3 (`A3_T1`, `A3_T8`), A4 and A6 added as `SNN_VARIANT` values with their own run tags in the three SNN notebooks; the synthetic check now stops only the main model and records an ablation's miss (`synthetic_check.json`). `run_all.sh`: the new steps and `ONLY=`. `report.md`: an ablation section with paired differences, the FAR check against the guarantee's expected value, AUROC after 5 posts, FAR for Indicator/Supportive users and the miss rate, and the dense-equivalent operation count; the A2–A6 ablations are kept out of the main tables. New figures: reliability diagrams, training curves, the hypothesis-rule test and the ablations. Smoke-tested on made-up data only; the ablations have not been run on the real data. |
| 2026-12-09 | Ablations A2 (two variants), A3 (two), A4 and A6 run on both datasets with `ONLY=` (test-set runs 18–29, section 8), no errors; `report.md` rebuilt with 26 model results across both datasets, no warnings. A2 (no recurrence) and A3 (T = 8) missed the synthetic check, as in the smoke test, and are reported as such. A4's notebooks print two harmless numeric warnings: the sigmoid overflows to 0 for large scores with γ = 1, and the SD of its infinite half-life is NaN (shown as ∞). |
| 2026-12-10 | Repository set up (git, first commit today; the history before this date is this change log). `A1.ipynb` and `A8_time_leak.ipynb` retired to `archive/`: they were copies of `snn_spiking_sprt.ipynb` that differed only in the default `SNN_VARIANT` (checked cell by cell), so `run_all.sh` now runs A1 and A8 from the SNN notebook with `SNN_VARIANT=A1` / `A8`; their saved results are unchanged and `report.md` is identical apart from the notebook names. Every run's `config.json` now also records the git commit, whether tracked files had uncommitted changes, Python, the OS and the CPU. New: `scripts/smoke_test.sh` (the whole pipeline on made-up data from `scripts/make_synthetic_data.py`, about a minute on a CPU), `scripts/download_data.sh` (C-SSRS from Zenodo with a SHA-256 check), `README.md`, `requirements.txt` (pinned), `CONTRIBUTIONS.md`, `.gitignore` (no data, checkpoints or cache in the repository). `run_all.sh`: `SNN_ROOT` also sets where data are prepared and read by the report, executed notebooks go to `<SNN_OUT>/executed/`, and C-SSRS data are prepared if missing. `report.md` shows paths relative to the project folder. |
| 2026-12-10 | Report draft in `paper/` (LaTeX for pdfLaTeX + BibTeX, Overleaf's default; compiled without errors or overfull lines with Tectonic, not yet on Overleaf). KDD 2023 is presented as the primary dataset and Reddit C-SSRS, the proposal's dataset, as the replication; the proposal's other choices are unchanged and its deviations are listed in the report's appendix C. Its tables are generated from `report.md` by the new `scripts/make_paper_tables.py`, which also copies the figures. No new test-set run. The draft's main text (about 21 pages) is over the 4–6 page limit and still has to be trimmed. |
| 2026-12-10 | KDD 2023 is not shared: its use here is governed by an IRB process that does not allow sharing the data. The KDD 2023 runs' per-user and per-post test predictions (`test_users.csv`, `test_posts.csv`, which pair pseudonymous users with their risk labels and post times) were removed from the repository and from its history (before anything was pushed) and are git-ignored; they stay on the author's computer, so `report.md` and the paper's tables are unchanged. In a clone, `build_report.py` leaves out the parts that need them and says so. README: the data note and a new section, "Running without the KDD 2023 data"; the same note in `data_kdd2023/README.md` (and `prepare_kdd.py`, which writes it), `scripts/download_data.sh` and the paper. No new test-set run. |
| 2026-12-11 | Report cut to the course limit: the main text, with the contribution table and the AI tool declaration, now ends on page 6 (it was about 21 pages in the first draft, kept at the git tag `report-long-draft`). Kept in the main text: the research question and the falsification rule, every equation needed to reimplement the SNN, the conformal threshold and F_lat, all hyperparameters, seeds, splits and the hardware, and the main, hypothesis-rule and ablation tables in compact form (new `main_compact`, `rule_compact`, `ablation_compact` in `scripts/make_paper_tables.py`). Moved to the appendix: the derivations (the Bayes split of the posterior log-odds and the output neuron's moments now live there), the per-model statistics, figures and tables. Removed: the separate "Data, code and ethics" section (its points are now in the Data and Setup sections) and the draft date. Headings use the NeurIPS style file's spacing. `scripts/make_figures.py` also writes a column-width score-growth figure (`score_growth_col.pdf`); the wide one is byte-identical to before. No new test-set run; every number is unchanged. |
| 2026-12-11 | Report citations filled in: 15 references added (DOIs checked against Crossref), with no `[cite: ...]` marker left. Two claims changed with them. The literature search found prior work that calibrates the threshold of an online alarm with risk control (Schirmer et al., 2026, for unsafe LLM outputs), so contribution (2) now claims the conformal false-alarm threshold for early risk detection, not for sequential alarms in general, and the related work cites that paper. The sentence "We found no SNN for suicide-risk detection" now says "from text", because a spiking model for suicide ideation exists that works on brain MRI (Francis and Al-Hababi, 2025). Also: F_lat is attributed to Sadeque et al. (2018), its origin, and eRisk is cited for using it. The KDD 2023 annotation procedure is now stated in the Data section (checked against the paper). The limitations section now says the FAR exceeds alpha for 35% of calibration sets (P(Beta(4, 41) > 0.1)); the 37% it gave before is the share of runs whose FAR measured on 55 test users exceeds alpha, which the appendix still reports. No new test-set run; no result changed. |
| 2026-12-11 | Final version of the report, after a check against the course rubric: a fresh clone from GitHub installed, passed the smoke test and rebuilt every paper table byte for byte; an independent recomputation of the metrics from the saved C-SSRS predictions matched to 1e-8; and every number in the main text was traced to `report.md` or the tables. Text corrected where it said more than the numbers: the conclusion now says "earlier and better-calibrated" (the SNN does alarm earlier than default B2); "the guarantee holds" became "consistent with the guarantee" (the SNN's mean FAR is 0.108 against an expected 0.089); the AUROC range covers the models of Table 1 (0.675–0.710); the median gap is the pooled one (13.0 days; the data table gives the median of user medians, 18.2); B3 trains on full timelines (the setup said 100 posts); A4 is "never earlier in any fold" (on C-SSRS one fold ties); T = 8 gives slightly earlier alarms on KDD 2023; removing recurrence and removing the leak are described by what they change; B2 and the SNN are both described as not tuned on these data. Notation: the output bias is w_0, γ = σ(a_γ), and M is the number of training users. Appendix: B2's masking is exact for the scores but not for its training loss; the fold file is regenerated by the preparation scripts. README: the statement on test-set use now matches the paper (two C-SSRS choices were made after seeing test results). CONTRIBUTIONS.md: the conformal threshold is credited as applied to early risk detection, citing Schirmer et al. (2026), and F_lat to Sadeque et al. (2018). Draft markers off; AI tool declaration finalised (it now also names literature search). No new test-set run; no result changed. |
