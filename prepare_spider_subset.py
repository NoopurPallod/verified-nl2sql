"""
Filters Spider's dev.json down to a chosen subset of databases and reformats it
into the {db_path, question, gold_sql} shape eval_harness.py expects.

Usage:
    python prepare_spider_subset.py /path/to/spider/root
"""
import json
import os
import random
import sys

# Edit this list to change which databases you're using
CHOSEN_DB_IDS = [
    "concert_singer",
    "world_1",
    "car_1",
    "dog_kennels",
    "museum_visit",
    "employee_hire_evaluation",
    "network_1",
    "wta_1",
]

# Cap per-database question count so the total stays in a reasonable ~120-150 range
# instead of pulling everything (which could be 500+ questions and blow through
# free-tier API rate limits).
MAX_PER_DB = 18
RANDOM_SEED = 42  # fixed seed so your sample is reproducible if you re-run this


def main(spider_root: str):
    dev_path = os.path.join(spider_root, "dev.json")
    if not os.path.exists(dev_path):
        print(f"Could not find dev.json at {dev_path}. Check your spider_root path.")
        sys.exit(1)

    with open(dev_path, encoding="utf-8") as f:
        dev_data = json.load(f)

    # Group by db_id first
    by_db = {}
    for entry in dev_data:
        db_id = entry["db_id"]
        if db_id not in CHOSEN_DB_IDS:
            continue
        by_db.setdefault(db_id, []).append(entry)

    random.seed(RANDOM_SEED)
    filtered = []
    missing_dbs = set()

    for db_id, entries in by_db.items():
        db_path = os.path.join(spider_root, "database", db_id, f"{db_id}.sqlite")
        if not os.path.exists(db_path):
            missing_dbs.add(db_id)
            continue

        sample = random.sample(entries, min(MAX_PER_DB, len(entries)))

        for entry in sample:
            filtered.append({
                "db_path": db_path.replace("\\", "/"),
                "question": entry["question"],
                "gold_sql": entry["query"],
            })

    if missing_dbs:
        print(f"WARNING: could not find .sqlite files for: {missing_dbs}")
        print("Check that CHOSEN_DB_IDS match folder names under database/")

    output_path = "test_set_spider.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(filtered, f, indent=2)

    # Print a per-database breakdown so you know coverage before running the full eval
    counts = {}
    for item in filtered:
        db_name = item["db_path"].split("/")[-1].replace(".sqlite", "")
        counts[db_name] = counts.get(db_name, 0) + 1

    print(f"\nWrote {len(filtered)} questions to {output_path}")
    print("Breakdown by database:")
    for db_name, count in sorted(counts.items()):
        print(f"  {db_name}: {count} questions")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python prepare_spider_subset.py /path/to/spider/root")
        sys.exit(1)
    main(sys.argv[1])
