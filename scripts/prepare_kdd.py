#!/usr/bin/env python3
"""Reshape the KDD 2023 bipolar/suicide Reddit file into the project's per-post and per-user tables.

Source: KDD2023_dataset/2301292000_bf_sliding.json, a JSON list with one record per post. Only five fields are
used: id (post id), author, created_utc, cur_su_y (post-level suicide risk 0-3 = Indicator, Ideation, Behavior,
Attempt) and body_pre (post text). Subreddit, the bipolar labels and the precomputed embeddings are ignored.

Writes to OUT_DIR (same layout as scripts/prepare_data.py, plus time and post-label columns):
  posts.csv   one row per post, users in id order, each user's posts in time order (post_idx 1 = oldest)
  users.csv   one row per user with fixed label-stratified CV splits (5 outer folds, 60/20/20 inner roles)
  stats.json  counts of the cleaning steps (read by scripts/build_report.py)
  README.md   column definitions and known issues

Usage:
  python3 -I scripts/prepare_kdd.py KDD2023_dataset/2301292000_bf_sliding.json data_kdd2023/

Cleaning:
  * created_utc comes in two formats: "YYYY-MM-DD H:MM:SS" (UTC) and epoch milliseconds as a string. Both are
    parsed to UTC; both forms of the same post give the same instant.
  * The same (author, id) can appear twice (once per timestamp format). Duplicates are dropped; if the copies
    disagree on cur_su_y, the higher (more severe) label is kept.
  * User ids are pseudonyms ("kdd-0000", ...), assigned in sorted order of the Reddit user name, so the files hold
    no user names and the mapping can be rebuilt from the source.
  * User label = the most severe post label; at_risk = any post at Ideation or above ("ever at risk").
    onset_post = position of the user's first at-risk post (empty if never at risk).

Standard library only. Deterministic: the same input always gives the same files. The source (~400 MB) is read
one record at a time, so only the five fields are kept in memory.
"""
import argparse
import collections
import csv
import json
import random
import statistics
from datetime import datetime, timezone
from pathlib import Path

POST_LABELS = ["Indicator", "Ideation", "Behavior", "Attempt"]  # cur_su_y 0..3
LABELS = ["Supportive", "Indicator", "Ideation", "Behavior", "Attempt"]  # C-SSRS order, as in prepare_data.py
AT_RISK_MIN = 1  # cur_su_y >= 1 (Ideation, Behavior, Attempt) = at risk, as in the C-SSRS data
N_FOLDS = 5
INNER_PATTERN = ["fit", "fit", "fit", "val", "cal"]  # 60/20/20 of the non-test users
SEED = 2026
FIELDS = ("id", "author", "created_utc", "cur_su_y", "body_pre")


def iter_records(path: Path):
    """Yield the records of a top-level JSON list one at a time (keeps only FIELDS of each record)."""
    text = path.read_text(encoding="utf-8")
    dec = json.JSONDecoder()
    i, n = 0, len(text)

    def skip_ws(j):
        while j < n and text[j] in " \t\r\n":
            j += 1
        return j

    i = skip_ws(i)
    assert text[i] == "[", "expected a JSON list"
    i = skip_ws(i + 1)
    if text[i] == "]":
        return
    while True:
        obj, i = dec.raw_decode(text, i)
        yield {k: obj.get(k) for k in FIELDS}
        i = skip_ws(i)
        if text[i] == ",":
            i = skip_ws(i + 1)
        elif text[i] == "]":
            return
        else:
            raise ValueError(f"unexpected character {text[i]!r} at offset {i}")


def parse_time(value) -> datetime:
    """created_utc -> aware UTC datetime. Accepts epoch ms/s (number or digit string) or 'YYYY-MM-DD H:MM:SS'."""
    if isinstance(value, (int, float)) or (isinstance(value, str) and value.strip().isdigit()):
        x = float(value)
        return datetime.fromtimestamp(x / 1000 if x > 1e11 else x, tz=timezone.utc)
    s = str(value).strip().replace("T", " ").rstrip("Z")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, fmt).replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    raise ValueError(f"cannot parse created_utc {value!r}")


def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def label_key(u):
    return LABELS.index(u["label"])


def assign_splits(users):
    """Same scheme as scripts/prepare_data.py: 5 label-stratified outer folds (round-robin over a shuffled,
    label-sorted list) and, per fold, label-stratified fit/val/cal roles (60/20/20) for the other users."""
    rng = random.Random(SEED)
    pool = users[:]
    rng.shuffle(pool)
    pool.sort(key=label_key)
    for i, u in enumerate(pool):
        u["fold"] = i % N_FOLDS
    for f in range(N_FOLDS):
        rest = [u for u in users if u["fold"] != f]
        random.Random(SEED + 1 + f).shuffle(rest)
        rest.sort(key=label_key)
        for i, u in enumerate(rest):
            u[f"role_f{f}"] = INNER_PATTERN[i % len(INNER_PATTERN)]
        for u in users:
            if u["fold"] == f:
                u[f"role_f{f}"] = "test"


README = """# KDD 2023 bipolar / suicide-risk Reddit timelines, one row per post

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

## posts.csv ({n_posts:,} rows)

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

## users.csv ({n_users} rows)

user_id, label, label_ord, at_risk, n_posts, n_words, timeline_truncated (always 0), fold, role_f0 … role_f4,
then: onset_post (position of the first at-risk post; empty if never at risk), n_posts_at_risk, first_post_utc,
last_post_utc, span_days, median_gap_days, days_to_onset (days from the first post to the onset post).
`role_f{{f}}` is the user's role when fold f is the test fold: `test`, `fit`, `val` or `cal` (about 164 / 393 /
131 / 131 users). Splits are stratified by the user label, seed 2026, with the same procedure as the C-SSRS data.

## Numbers

{numbers}

## Known issues

- **Duplicates:** {n_dup_rows} rows repeat a post already in the file (same author and id, same text, the same
  instant written in the other timestamp format). They are dropped. {n_dup_conflict} pairs disagree on the label;
  the more severe label is kept.
- **Mixed timestamp formats:** `"YYYY-MM-DD H:MM:SS"` (UTC; the hour may have one digit) and epoch milliseconds.
- **Risk is often visible from the start:** {n_onset1} of {n_pos} at-risk users are at risk in their first post, so
  for them no alarm can come before the onset.
- **No Supportive class:** users who are never at risk have only Indicator posts.
- **Short timelines:** {n_k_le3} users have ≤ 3 posts; at most {k_max} posts per user.
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path, help="2301292000_bf_sliding.json")
    ap.add_argument("out_dir", type=Path)
    args = ap.parse_args()

    # ---- read and de-duplicate ----
    by_key, n_rows, n_dup_rows, n_dup_conflict, n_time_conflict = {}, 0, 0, 0, 0
    for r in iter_records(args.src):
        n_rows += 1
        lab = int(r["cur_su_y"])
        assert 0 <= lab <= 3, f"cur_su_y out of range: {r['cur_su_y']!r}"
        rec = {"author": str(r["author"]), "post_id": str(r["id"]), "t": parse_time(r["created_utc"]),
               "y": lab, "text": "" if r["body_pre"] is None else str(r["body_pre"])}
        key = (rec["author"], rec["post_id"])
        if key in by_key:
            n_dup_rows += 1
            old = by_key[key]
            if old["y"] != rec["y"]:
                n_dup_conflict += 1
                old["y"] = max(old["y"], rec["y"])
            if old["t"] != rec["t"]:
                n_time_conflict += 1
                old["t"] = min(old["t"], rec["t"])
            if old["text"] != rec["text"] and len(rec["text"]) > len(old["text"]):
                old["text"] = rec["text"]
            continue
        by_key[key] = rec

    # ---- timelines ----
    timelines = collections.defaultdict(list)
    for rec in by_key.values():
        timelines[rec["author"]].append(rec)
    authors = sorted(timelines)
    width = max(4, len(str(len(authors) - 1)))
    users = []
    for i, a in enumerate(authors):
        posts = sorted(timelines[a], key=lambda p: (p["t"], int(p["post_id"]) if p["post_id"].isdigit() else 0,
                                                    p["post_id"]))
        ys = [p["y"] for p in posts]
        top = max(ys)
        onset = next((k for k, v in enumerate(ys, start=1) if v >= AT_RISK_MIN), None)
        t0 = posts[0]["t"]
        days = [(p["t"] - t0).total_seconds() / 86400 for p in posts]
        gaps = [b - a for a, b in zip(days, days[1:])]
        users.append({
            "user_id": f"kdd-{i:0{width}d}",
            "label": POST_LABELS[top],
            "label_ord": top + 1,
            "at_risk": int(top >= AT_RISK_MIN),
            "n_posts": len(posts),
            "n_words": sum(len(p["text"].split()) for p in posts),
            "timeline_truncated": 0,
            "onset_post": onset if onset is not None else "",
            "n_posts_at_risk": sum(v >= AT_RISK_MIN for v in ys),
            "first_post_utc": iso(posts[0]["t"]),
            "last_post_utc": iso(posts[-1]["t"]),
            "span_days": round(days[-1], 4),
            "median_gap_days": round(statistics.median(gaps), 4) if gaps else "",
            "days_to_onset": round(days[onset - 1], 4) if onset is not None else "",
            "_posts": posts,
        })
    assign_splits(users)

    # ---- write ----
    args.out_dir.mkdir(parents=True, exist_ok=True)
    user_cols = (["user_id", "label", "label_ord", "at_risk", "n_posts", "n_words", "timeline_truncated", "fold"]
                 + [f"role_f{f}" for f in range(N_FOLDS)]
                 + ["onset_post", "n_posts_at_risk", "first_post_utc", "last_post_utc", "span_days",
                    "median_gap_days", "days_to_onset"])
    with (args.out_dir / "users.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=user_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(users)
    post_cols = ["user_id", "post_idx", "n_posts", "text", "n_words", "post_truncated", "label", "label_ord",
                 "at_risk", "fold", "post_id", "created_utc", "post_label", "post_label_ord", "post_at_risk"]
    with (args.out_dir / "posts.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(post_cols)
        for u in users:
            for k, p in enumerate(u["_posts"], start=1):
                w.writerow([u["user_id"], k, u["n_posts"], p["text"], len(p["text"].split()), 0, u["label"],
                            u["label_ord"], u["at_risk"], u["fold"], p["post_id"], iso(p["t"]),
                            POST_LABELS[p["y"]], p["y"] + 1, int(p["y"] >= AT_RISK_MIN)])

    # ---- round-trip check ----
    with (args.out_dir / "posts.csv").open(encoding="utf-8", newline="") as fh:
        back = collections.defaultdict(list)
        for row in csv.DictReader(fh):
            back[row["user_id"]].append((int(row["post_idx"]), row["text"], row["created_utc"]))
    for u in users:
        got = sorted(back[u["user_id"]])
        assert [t for _, t, _ in got] == [p["text"] for p in u["_posts"]], f"round-trip mismatch for {u['user_id']}"
        assert [c for _, _, c in got] == sorted(c for _, _, c in got), f"posts out of time order: {u['user_id']}"

    # ---- summary ----
    K = [u["n_posts"] for u in users]
    pos = [u for u in users if u["at_risk"]]
    post_lab = collections.Counter(POST_LABELS[p["y"]] for u in users for p in u["_posts"])
    all_gaps = [b - a for u in users for a, b in zip(
        [(p["t"] - u["_posts"][0]["t"]).total_seconds() / 86400 for p in u["_posts"]],
        [(p["t"] - u["_posts"][0]["t"]).total_seconds() / 86400 for p in u["_posts"]][1:])]
    stats = {
        "source": str(args.src.name), "rows_in_source": n_rows, "duplicate_rows_dropped": n_dup_rows,
        "duplicate_pairs_label_conflict": n_dup_conflict, "duplicate_pairs_time_conflict": n_time_conflict,
        "n_users": len(users), "n_posts": sum(K), "n_at_risk": len(pos), "share_at_risk": len(pos) / len(users),
        "user_labels": dict(collections.Counter(u["label"] for u in users)),
        "post_labels": dict(post_lab),
        "posts_per_user": {"median": statistics.median(K), "mean": sum(K) / len(K), "min": min(K), "max": max(K),
                           "n_le3": sum(k <= 3 for k in K), "n_eq1": sum(k == 1 for k in K)},
        "onset_post": {"median": statistics.median([u["onset_post"] for u in pos]),
                       "n_at_post1": sum(u["onset_post"] == 1 for u in pos)},
        "span_days_median": statistics.median([u["span_days"] for u in users]),
        "gap_days_median": statistics.median(all_gaps) if all_gaps else None,
        "first_post": min(u["first_post_utc"] for u in users), "last_post": max(u["last_post_utc"] for u in users),
        "words_per_post_median": statistics.median([len(p["text"].split()) for u in users for p in u["_posts"]]),
        "folds": {},
    }
    for f in range(N_FOLDS):
        roles = collections.Counter(u[f"role_f{f}"] for u in users)
        stats["folds"][f] = {**roles, "cal_not_at_risk": sum(1 for u in users if u[f"role_f{f}"] == "cal"
                                                              and not u["at_risk"])}
    (args.out_dir / "stats.json").write_text(json.dumps(stats, indent=1))
    numbers = "\n".join([
        f"- {n_rows:,} source rows → {stats['n_posts']:,} posts after dropping {n_dup_rows} duplicates; "
        f"{len(users)} users, {len(pos)} ever at risk ({100 * len(pos) / len(users):.1f}%).",
        f"- User labels: {stats['user_labels']}. Post labels: {stats['post_labels']}.",
        f"- Posts per user: median {stats['posts_per_user']['median']:g}, max {max(K)}; "
        f"{stats['posts_per_user']['n_le3']} users have ≤ 3 posts, {stats['posts_per_user']['n_eq1']} have one.",
        f"- Onset (first at-risk post): median post {stats['onset_post']['median']:g}; "
        f"{stats['onset_post']['n_at_post1']} at-risk users are at risk in their first post.",
        f"- Time: posts from {stats['first_post'][:10]} to {stats['last_post'][:10]}; median gap between a user's "
        f"posts {stats['gap_days_median']:.1f} days; median timeline span {stats['span_days_median']:.0f} days.",
        f"- Calibration users who are not at risk per fold (n0): "
        f"{[stats['folds'][f]['cal_not_at_risk'] for f in range(N_FOLDS)]}.",
    ])
    (args.out_dir / "README.md").write_text(README.format(
        n_posts=stats["n_posts"], n_users=len(users), numbers=numbers, n_dup_rows=n_dup_rows,
        n_dup_conflict=n_dup_conflict, n_onset1=stats["onset_post"]["n_at_post1"], n_pos=len(pos),
        n_k_le3=stats["posts_per_user"]["n_le3"], k_max=max(K)))

    print(numbers)
    for f in range(N_FOLDS):
        print(f"fold {f}: {stats['folds'][f]}")
    if n_time_conflict:
        print(f"warning: {n_time_conflict} duplicate pairs had different times; the earlier one was kept")
    print(f"wrote {args.out_dir / 'posts.csv'}, users.csv, stats.json, README.md (round-trip verified)")


if __name__ == "__main__":
    main()
