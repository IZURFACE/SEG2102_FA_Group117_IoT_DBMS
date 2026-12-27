import os
import random
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from pymongo import MongoClient

MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
DB_NAME = "seg2102_iot"
COLLECTION_NAME = "sensor_logs_ts"
N_ROWS = 100_000
BATCH_SIZE = 5_000
RESULTS_CSV = Path("results/benchmark_summary.csv")

SQLITE_BASELINE = {
    "db": "SQLite (Baseline)",
    "rows": N_ROWS,
    "writes_per_sec": 400771.7,
    "avg_query_ms": 11.601,
    "p95_query_ms": 11.955,
}


def generate_docs(n: int):
    start = datetime.now(timezone.utc) - timedelta(days=7)
    zones = ["Z1", "Z2", "Z3", "Z4"]
    rng = random.Random(42)
    docs = []
    for i in range(n):
        fill_level = round(rng.uniform(5.0, 98.0), 2)
        docs.append(
            {
                "ts": start + timedelta(seconds=i),
                "meta": {
                    "device_id": f"esp32_{i % 50:02d}",
                    "zone_id": zones[i % len(zones)],
                },
                "fill_level_pct": fill_level,
                "distance_cm": round(max(2.0, 120.0 - fill_level), 2),
                "alert_triggered": 1 if fill_level >= 85.0 else 0,
            }
        )
    return docs


def save_summary(mongo_row: dict):
    RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    rows = [SQLITE_BASELINE, mongo_row]
    if RESULTS_CSV.exists():
        existing = pd.read_csv(RESULTS_CSV)
        existing = existing[existing["db"] != mongo_row["db"]]
        rows = existing.to_dict("records") + [mongo_row]
        if "SQLite (Baseline)" not in existing["db"].values:
            rows.insert(0, SQLITE_BASELINE)
    pd.DataFrame(rows).to_csv(RESULTS_CSV, index=False)


def main():
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    db = client[DB_NAME]

    if COLLECTION_NAME in db.list_collection_names():
        db.drop_collection(COLLECTION_NAME)

    db.create_collection(
        COLLECTION_NAME,
        timeseries={
            "timeField": "ts",
            "metaField": "meta",
            "granularity": "seconds",
        },
    )
    col = db[COLLECTION_NAME]

    docs = generate_docs(N_ROWS)
    t0 = time.perf_counter()
    for i in range(0, len(docs), BATCH_SIZE):
        col.insert_many(docs[i : i + BATCH_SIZE], ordered=False)
    write_sec = time.perf_counter() - t0
    writes_per_sec = N_ROWS / write_sec

    pipeline = [
        {"$match": {"meta.zone_id": "Z1", "alert_triggered": 1}},
        {
            "$group": {
                "_id": "$meta.zone_id",
                "avg_fill": {"$avg": "$fill_level_pct"},
                "cnt": {"$sum": 1},
            }
        },
    ]

    latencies_ms = []
    for _ in range(50):
        q0 = time.perf_counter()
        list(col.aggregate(pipeline))
        latencies_ms.append((time.perf_counter() - q0) * 1000)

    avg_ms = float(np.mean(latencies_ms))
    p95_ms = float(np.percentile(latencies_ms, 95))

    print(f"Writes/sec: {writes_per_sec:.1f}")
    print(f"Avg query latency (ms): {avg_ms:.3f}")
    print(f"P95 query latency (ms): {p95_ms:.3f}")

    save_summary(
        {
            "db": "MongoDB Time-Series",
            "rows": N_ROWS,
            "writes_per_sec": round(writes_per_sec, 1),
            "avg_query_ms": round(avg_ms, 3),
            "p95_query_ms": round(p95_ms, 3),
        }
    )
    client.close()


if __name__ == "__main__":
    main()