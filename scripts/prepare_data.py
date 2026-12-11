#!/usr/bin/env python3
"""Reshape Reddit C-SSRS (Gaur et al. 2019, Zenodo 2667859) from one row per user to one row per post.

Writes two files to OUT_DIR:
  posts.csv  one row per post, in the order the posts appear in the source list (post_idx 1 = first).
  users.csv  one row per user, with fixed label-stratified CV splits (outer test fold + 60/20/20 inner roles).

Usage:
  python3 -I scripts/prepare_data.py 500_Reddit_users_posts_labels.csv data/

Standard library only. Deterministic: the same input always gives the same files.
"""
import argparse
import ast
import collections
import csv
import random
import sys
from pathlib import Path

LABELS = ["Supportive", "Indicator", "Ideation", "Behavior", "Attempt"]  # C-SSRS severity order -> label_ord 0..4
AT_RISK = {"Ideation", "Behavior", "Attempt"}
N_FOLDS = 5
INNER_PATTERN = ["fit", "fit", "fit", "val", "cal"]  # 60/20/20 of the 400 non-test users
SEED = 2026

csv.field_size_limit(sys.maxsize)


def parse_posts(field):
    """Return (posts, truncated).

    The Post field is a Python list literal. 28 fields stop at exactly 32,759 characters, cut off mid-post
    (a spreadsheet cell limit), so they lack the closing quote and bracket. Closing the open string recovers
    every post up to the cut; the last one is partial.
    """
    try:
        return ast.literal_eval(field), False
    except (ValueError, SyntaxError):
        pass
    for tail in ("']", '"]', "\\']", '\\"]'):
        try:
            return ast.literal_eval(field + tail), True
        except (ValueError, SyntaxError):
            continue
    raise ValueError(f"cannot parse Post field starting {field[:60]!r}")


def label_key(u):
    return LABELS.index(u["label"])


def assign_splits(users):
    """Outer: 5 label-stratified folds of 100 users. Inner (per fold): 240 fit / 80 val / 80 cal, label-stratified."""
    rng = random.Random(SEED)
    pool = users[:]
    rng.shuffle(pool)
    pool.sort(key=label_key)  # stable sort: shuffled within each label, labels contiguous
    for i, u in enumerate(pool):
        u["fold"] = i % N_FOLDS  # round-robin over label-sorted list = stratified, exactly 100 per fold

    for f in range(N_FOLDS):
        rest = [u for u in users if u["fold"] != f]
        random.Random(SEED + 1 + f).shuffle(rest)
        rest.sort(key=label_key)
        for i, u in enumerate(rest):
            u[f"role_f{f}"] = INNER_PATTERN[i % len(INNER_PATTERN)]
        for u in users:
            if u["fold"] == f:
                u[f"role_f{f}"] = "test"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path, help="500_Reddit_users_posts_labels.csv")
    ap.add_argument("out_dir", type=Path)
    args = ap.parse_args()

    with args.src.open(encoding="utf-8", newline="") as fh:
        raw = list(csv.DictReader(fh))

    users = []
    for r in raw:
        posts, truncated = parse_posts(r["Post"])
        label = r["Label"].strip()
        assert label in LABELS, label
        users.append({
            "user_id": r["User"].strip(),
            "label": label,
            "label_ord": LABELS.index(label),
            "at_risk": int(label in AT_RISK),
            "n_posts": len(posts),
            "n_words": sum(len(p.split()) for p in posts),
            "timeline_truncated": int(truncated),
            "_posts": posts,
        })
    assign_splits(users)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    user_cols = ["user_id", "label", "label_ord", "at_risk", "n_posts", "n_words", "timeline_truncated", "fold"] + [
        f"role_f{f}" for f in range(N_FOLDS)
    ]
    with (args.out_dir / "users.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=user_cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(users)

    post_cols = ["user_id", "post_idx", "n_posts", "text", "n_words", "post_truncated",
                 "label", "label_ord", "at_risk", "fold"]
    with (args.out_dir / "posts.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(post_cols)
        for u in users:
            K = u["n_posts"]
            for k, text in enumerate(u["_posts"], start=1):
                w.writerow([u["user_id"], k, K, text, len(text.split()),
                            int(u["timeline_truncated"] and k == K),
                            u["label"], u["label_ord"], u["at_risk"], u["fold"]])

    # ---- round-trip check and summary ----
    with (args.out_dir / "posts.csv").open(encoding="utf-8", newline="") as fh:
        back = collections.defaultdict(list)
        for row in csv.DictReader(fh):
            back[row["user_id"]].append((int(row["post_idx"]), row["text"]))
    for u in users:
        got = [t for _, t in sorted(back[u["user_id"]])]
        assert got == u["_posts"], f"round-trip mismatch for {u['user_id']}"

    n_posts = sum(u["n_posts"] for u in users)
    print(f"users: {len(users)}  posts: {n_posts}  truncated timelines: {sum(u['timeline_truncated'] for u in users)}")
    print("labels:", dict(collections.Counter(u["label"] for u in users)))
    for f in range(N_FOLDS):
        roles = collections.Counter(u[f"role_f{f}"] for u in users)
        cal_neg = sum(1 for u in users if u[f"role_f{f}"] == "cal" and not u["at_risk"])
        test_lab = collections.Counter(u["label"] for u in users if u["fold"] == f)
        print(f"fold {f}: {dict(roles)}  cal not-at-risk n0={cal_neg}  test labels={dict(test_lab)}")
    print(f"wrote {args.out_dir / 'posts.csv'} and {args.out_dir / 'users.csv'} (round-trip verified)")


if __name__ == "__main__":
    main()
