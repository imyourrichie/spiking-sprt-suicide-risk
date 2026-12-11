# Reddit C-SSRS, one row per post

Source: Gaur et al. 2019, Zenodo 10.5281/zenodo.2667859 (CC BY 4.0), file `500_Reddit_users_posts_labels.csv`.
Regenerate with:

```
python3 -I scripts/prepare_data.py 500_Reddit_users_posts_labels.csv data/
```

## posts.csv (9,127 rows)

| column | meaning |
|---|---|
| user_id | original ID (`user-0` … `user-499`) |
| post_idx | position k in the user's list, 1-based. SASI (Sawhney et al. 2022) states the list is chronological, oldest first; the dataset itself does not say so and has no timestamps |
| n_posts | K, the user's number of posts |
| text | post text, unchanged from the source |
| n_words | whitespace word count |
| post_truncated | 1 if this post was cut off by the source file's 32,759-character limit (last post of 28 users) |
| label, label_ord, at_risk | user-level label (repeated on each post); label_ord 0–4 = Supportive, Indicator, Ideation, Behavior, Attempt; at_risk = Ideation/Behavior/Attempt |
| fold | the user's outer test fold (0–4) |

## users.csv (500 rows)

user_id, label, label_ord, at_risk, n_posts, n_words, timeline_truncated, fold, role_f0 … role_f4.
`role_f{f}` is the user's role when fold f is the test fold: `test` (100), `fit` (240), `val` (80), `cal` (80).
All splits are stratified by the 5-class label, seed 2026. Every fold has n0 = 33 not-at-risk calibration users.

## Known issues in the source

- **No timestamps.** Only order is known; "time" means post count.
- **28 truncated timelines** (9 Supportive, 6 Indicator, 6 Ideation, 4 Behavior, 3 Attempt). The source field stops at
  32,759 characters, so their last post is partial and any later posts are missing. SASI's reported max of 292 posts
  matches this file, so SASI used the same truncated data.
- **Word substitutions from the authors' entity normalization**, e.g. "like" → "Hyperactive behavior" (~1,600 times),
  "left" → "Ventricular Dysfunction, Left", "week" → "Asthenia", "pain" → "Ache"/"Pain". Apostrophes are stripped
  ("Im", "dont").
- **Short timelines:** 64 users have 1 post, 147 have ≤ 3. Median K differs by label (Supportive 5.5, Behavior 12).
- 166 posts exceed ~380 words (≈ 512 tokens); 11 short replies ("Thank you", "No") appear in more than one user.
