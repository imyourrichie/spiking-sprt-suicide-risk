#!/usr/bin/env python3
"""Write made-up Reddit timelines in the KDD 2023 file format, for the smoke test (scripts/smoke_test.sh).

No real posts: every post is a bag of random everyday words, and posts labelled at risk also contain risk words, so
the task is learnable. The file has the quirks of the real one that scripts/prepare_kdd.py must handle: two timestamp
formats (epoch milliseconds and "YYYY-MM-DD H:MM:SS" with one-digit hours), duplicate rows in the other format
(some with a conflicting label), unused fields, and records in random order.

Usage:
  python3 scripts/make_synthetic_data.py smoke_out/raw/synthetic_kdd2023.json [--users 160] [--seed 7]

Standard library only; the same arguments always give the same file.
"""
import argparse
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

VOCAB = ("feel tired today work friend mood sleep night music walk doctor meds happy sad lonely talk family help hope "
         "plan pain end want life tomorrow better worse anxious manic calm week").split()
RISK = "kill myself die pills overdose goodbye hopeless suicide attempt plan".split()


def make_records(n_users: int, seed: int) -> list:
    rng = random.Random(seed)
    recs, post_id = [], 900000
    for a in range(n_users):
        author = f"synthetic_user_{a:03d}_" + "".join(rng.choice("abcdefgh") for _ in range(4))
        n_posts = rng.choice([1, 2, 3] + list(range(4, 15)))
        onset = rng.randint(1, n_posts) if rng.random() < 0.65 else None   # ~65% ever at risk, as in KDD 2023
        t = datetime(2015, 1, 1, tzinfo=timezone.utc) + timedelta(days=rng.uniform(0, 1800))
        for k in range(1, n_posts + 1):
            if k > 1:
                t += timedelta(days=rng.expovariate(1 / 13), seconds=rng.randint(0, 86399))   # median gap ~9 days
            if onset is None or k < onset:
                label = 0                                        # Indicator
            elif k == onset:
                label = rng.choice([1, 1, 2, 3])                 # Ideation, Behavior or Attempt
            else:
                label = rng.choice([0, 0, 1, 2, 3])
            words = [rng.choice(VOCAB) for _ in range(rng.randint(3, 60))] + [rng.choice(RISK) for _ in range(2 * label)]
            rng.shuffle(words)
            post_id += 1
            ms = str(int(t.timestamp() * 1000))
            text_time = t.strftime("%Y-%m-%d ") + f"{t.hour}:{t.minute:02d}:{t.second:02d}"
            rec = {"id": post_id, "author": author, "created_utc": ms if rng.random() < 0.5 else text_time,
                   "subreddit": "SuicideWatch" if label else "bipolar", "cur_bp_y": rng.randint(0, 3),
                   "cur_su_y": label, "body_pre": " ".join(words),
                   "sb_350": [round(rng.gauss(0, 1), 3) for _ in range(4)]}
            recs.append(rec)
            if rng.random() < 0.03:                              # duplicate row in the other timestamp format
                dup = dict(rec, created_utc=text_time if rec["created_utc"] == ms else ms)
                if rng.random() < 0.3:
                    dup["cur_su_y"] = min(3, label + 1)          # conflicting label: prepare_kdd keeps the higher one
                recs.append(dup)
    rng.shuffle(recs)
    return recs


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path, help="JSON file to write")
    ap.add_argument("--users", type=int, default=160)
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    recs = make_records(a.users, a.seed)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(recs))
    print(f"wrote {len(recs)} made-up posts of {a.users} users to {a.out}")


if __name__ == "__main__":
    main()
