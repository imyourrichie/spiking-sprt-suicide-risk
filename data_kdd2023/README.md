# KDD 2023 bipolar / suicide-risk Reddit timelines, one row per post

**Not shared.** The dataset is released by its authors only on request, and its use in this project is governed by an
IRB process that does not allow the data to be shared. Only this README and `stats.json` (counts) are in the
repository; `posts.csv`, `users.csv` and the per-user test predictions of the KDD 2023 runs stay local. The main
README ("Running without the KDD 2023 data") shows how to run everything without it.

Source: `KDD2023_dataset/2301292000_bf_sliding.json` (Reddit posts from bipolar-disorder subreddits and
r/SuicideWatch with post-level suicide-risk labels; KDD 2023). Regenerate with:

```
python3 -I scripts/prepare_kdd.py KDD2023_dataset/2301292000_bf_sliding.json data_kdd2023/
```

Only `id`, `author`, `created_utc`, `cur_su_y` and `body_pre` are used. Subreddit, the bipolar labels (`cur_bp_y`)
and the precomputed embeddings are not used (the subreddit would reveal the label: r/SuicideWatch posts are mostly
labelled at risk).

## posts.csv (7,506 rows)

| column | meaning |
|---|---|
| user_id | pseudonym `kdd-0000` ..., in sorted order of the Reddit user name |
| post_idx | position k in the user's timeline, 1-based, **in time order** (ties broken by post id) |
| n_posts | K, the user's number of posts |
| text | `body_pre`, unchanged |
| n_words | whitespace word count |
| post_truncated | always 0 (kept for compatibility with the C-SSRS files) |
| label, label_ord, at_risk | **user-level** label, repeated on each post: the user's most severe post label; label_ord on the C-SSRS scale (1 Indicator … 4 Attempt); at_risk = ever at Ideation or above |
| fold | the user's outer test fold (0–4) |
| post_id | source `id` |
| created_utc | post time, ISO 8601 UTC |
| post_label, post_label_ord, post_at_risk | the **post's own** label (`cur_su_y`): name, C-SSRS ordinal, at risk (Ideation or above) |

## users.csv (818 rows)

user_id, label, label_ord, at_risk, n_posts, n_words, timeline_truncated (always 0), fold, role_f0 … role_f4,
then: onset_post (position of the first at-risk post; empty if never at risk), n_posts_at_risk, first_post_utc,
last_post_utc, span_days, median_gap_days, days_to_onset (days from the first post to the onset post).
`role_f{f}` is the user's role when fold f is the test fold: `test`, `fit`, `val` or `cal` (about 164 / 393 /
131 / 131 users). Splits are stratified by the user label, seed 2026, with the same procedure as the C-SSRS data.

## Numbers

- 7,592 source rows → 7,506 posts after dropping 86 duplicates; 818 users, 543 ever at risk (66.4%).
- User labels: {'Behavior': 133, 'Indicator': 275, 'Ideation': 331, 'Attempt': 79}. Post labels: {'Indicator': 6223, 'Behavior': 263, 'Ideation': 915, 'Attempt': 105}.
- Posts per user: median 7, max 30; 130 users have ≤ 3 posts, 5 have one.
- Onset (first at-risk post): median post 3; 180 at-risk users are at risk in their first post.
- Time: posts from 2010-03-06 to 2020-12-31; median gap between a user's posts 13.0 days; median timeline span 283 days.
- Calibration users who are not at risk per fold (n0): [44, 44, 44, 44, 44].

## Known issues

- **Duplicates:** 86 rows repeat a post already in the file (same author and id, same text, the same
  instant written in the other timestamp format). They are dropped. 5 pairs disagree on the label;
  the more severe label is kept.
- **Mixed timestamp formats:** `"YYYY-MM-DD H:MM:SS"` (UTC; the hour may have one digit) and epoch milliseconds.
- **Risk is often visible from the start:** 180 of 543 at-risk users are at risk in their first post, so
  for them no alarm can come before the onset.
- **No Supportive class:** users who are never at risk have only Indicator posts.
- **Short timelines:** 130 users have ≤ 3 posts; at most 30 posts per user.
