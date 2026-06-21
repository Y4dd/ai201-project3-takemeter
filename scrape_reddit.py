import requests
import json
import time
from collections import Counter
from datetime import datetime, timedelta

BASE_URL = "https://arctic-shift.photon-reddit.com/api"
SUBREDDIT = "cscareerquestions"
HEADERS = {"User-Agent": "takemeter-scraper/0.1"}

LABELS = {
    "student": [
        "internship", "intern", "college", "university", "bootcamp",
        "gpa", "freshman", "sophomore", "junior", "senior year",
        "cs degree", "new grad", "graduating", "graduate school",
        "grad school", "masters", "phd", "campus", "undergrad",
        "undergraduate", "co-op", "coop", "entry level", "first job",
        "no experience", "student",
    ],
    "job_search": [
        "applying", "application", "resume", "interview", "offer",
        "recruiter", "leetcode", "online assessment", "hiring",
        "job hunt", "job search", "rejection", "ghosted", "referral",
        "technical interview", "behavioral interview", "system design",
        "offer letter", "background check", "negotiat",
        "accepted", "rejected", "heard back", "linkedin", "indeed",
        "job board", "job posting",
    ],
    "on_the_job": [
        "salary", "raise", "promotion", "manager", "coworker", "pip",
        "layoff", "laid off", "fired", "remote", "wfh", "work from home",
        "hybrid", "office", "performance review", "annual review",
        "toxic", "my job", "my company", "my boss", "my manager",
        "quit", "quitting", "resignation", "job hop", "switching jobs",
        "currently working", "been at", "years of experience",
        "yoe", "senior engineer", "staff engineer", "principal",
    ],
}


def label_post(title: str, body: str) -> str:
    text = (title + " " + body).lower()
    scores = {label: 0 for label in LABELS}
    for label, keywords in LABELS.items():
        for kw in keywords:
            if kw in text:
                scores[label] += 1
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "job_search"


def fetch_posts(target: int = 1000) -> list[dict]:
    posts = []
    # Last year: 2025-06-21 to 2026-06-21
    after = "2025-06-21"
    before = "2026-06-21"
    current_before = before

    while len(posts) < target:
        params = {
            "subreddit": SUBREDDIT,
            "after": after,
            "before": current_before,
            "limit": "auto",
            "sort": "desc",
            "fields": "id,title,selftext,score,created_utc",
        }
        resp = requests.get(
            f"{BASE_URL}/posts/search",
            params=params,
            headers=HEADERS,
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json().get("data", [])

        if not data:
            break

        posts.extend(data)
        print(f"  Fetched {len(posts)} posts so far...")

        # Paginate: use oldest post's date as next `before`
        oldest = data[-1]["created_utc"]
        current_before = oldest

        if len(data) < 100:
            break

        time.sleep(1)

    return posts


def build_dataset(raw_posts: list[dict], top_n: int = 200) -> list[dict]:
    # Sort by score descending, take top N
    ranked = sorted(raw_posts, key=lambda p: p.get("score", 0), reverse=True)[:top_n]

    dataset = []
    for p in ranked:
        title = (p.get("title") or "").strip()
        body = (p.get("selftext") or "").strip()
        if body in ("[deleted]", "[removed]"):
            body = ""
        text = (title + ". " + body).strip(". ")
        dataset.append({
            "text": text,
            "label": label_post(title, body),
            "score": p.get("score", 0),
        })
    return dataset


def save_json(posts: list[dict], path: str = "dataset.json") -> None:
    records = [
        {"id": i + 1, "text": p["text"], "label": p["label"]}
        for i, p in enumerate(posts)
    ]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Saved {len(posts)} records to {path}")


def print_distribution(posts: list[dict]) -> None:
    counts = Counter(p["label"] for p in posts)
    total = len(posts)
    print("\nLabel distribution:")
    for label, count in sorted(counts.items()):
        print(f"  {label:12s}: {count:3d}  ({count/total*100:.1f}%)")
    print()


if __name__ == "__main__":
    print(f"Fetching posts from r/{SUBREDDIT} (last year)...")
    raw = fetch_posts(target=1000)
    print(f"Total fetched: {len(raw)}")

    dataset = build_dataset(raw, top_n=200)
    print_distribution(dataset)
    save_json(dataset)
    print("Done. Review dataset.json and correct mislabeled rows before fine-tuning.")
