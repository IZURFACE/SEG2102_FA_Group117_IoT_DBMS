# benchmarks/run_sqlite_baseline.py
"""
SQLite baseline benchmark for smart-city waste-bin IoT sensor data.
This test produces 100,000 simulated readings from 50 bins in 4 areas.
Then a ‘sensor_logs’ table (with index on zone_id and ts) is re-created.
Batch (of 5000) insertion rates are tested.
Finally, 50 area Z1 aggregated queries are executed and average and P95 response times recorded.
Note: As indicated, a non-seeded random number generator, local SQLite database,
indexed P95 and no ‘alert_triggered’ predicate are used-these factors should be recognised
when comparing with MongoDB testing outcomes.
"""

import random
import sqlite3
import time
from datetime import datetime, timedelta, timezone

# Benchmark configuration constants
DB_PATH = "iot_baseline.db"
N_ROWS = 100_000
BATCH_SIZE = 5_000


def generate_rows(n: int):
    """Generate `n` synthetic IoT sensor readings starting 7 days ago."""
    start = datetime.now(timezone.utc) - timedelta(days=7)
    zones = ["Z1", "Z2", "Z3", "Z4"]
    rows = []

    for i in range(n):
        # Increment timestamp by 1 second per record (ISO 8601 UTC string)
        ts = (start + timedelta(seconds=i)).isoformat()
        # Distribute readings across 50 simulated devices (esp32_00 .. esp32_49)
        device_id = f"esp32_{(i % 50):02d}"
        # Round-robin assignment across the 4 zones
        zone_id = zones[i % len(zones)]
        # Random fill level (%) — uses Python's default unseeded RNG
        fill_level = round(random.uniform(5.0, 98.0), 2)
        # Approximate remaining distance (cm), floored at 2.0 cm
        distance_cm = round(max(2.0, 120.0 - fill_level), 2)
        # Trigger alert flag when bin fullness reaches or exceeds 85%
        alert = 1 if fill_level >= 85.0 else 0

        rows.append((ts, device_id, zone_id, fill_level, distance_cm, alert))

    return rows


def main():
    # Connect to local SQLite database file (created if it does not exist)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # Reset table schema for a clean benchmark run
    cur.execute("DROP TABLE IF EXISTS sensor_logs")
    cur.execute("""
        CREATE TABLE sensor_logs (
            ts TEXT NOT NULL,
            device_id TEXT NOT NULL,
            zone_id TEXT NOT NULL,
            fill_level_pct REAL NOT NULL,
            distance_cm REAL NOT NULL,
            alert_triggered INTEGER NOT NULL
        )
    """)
    # Composite index to accelerate zone- and time-based queries
    cur.execute("CREATE INDEX idx_zone_ts ON sensor_logs(zone_id, ts)")
    conn.commit()

    # Pre-generate synthetic dataset in memory before timing writes
    rows = generate_rows(N_ROWS)

    # Measure batch write throughput using high-resolution performance counter
    t0 = time.perf_counter()
    for i in range(0, len(rows), BATCH_SIZE):
        cur.executemany(
            "INSERT INTO sensor_logs VALUES (?, ?, ?, ?, ?, ?)",
            rows[i : i + BATCH_SIZE],
        )
        conn.commit()
    write_sec = time.perf_counter() - t0

    # Measure aggregation query latency across 50 repeated executions
    # Note: Filters by zone_id = 'Z1' only (does not filter alert_triggered = 1)
    latencies_ms = []
    for _ in range(50):
        q0 = time.perf_counter()
        cur.execute("""
            SELECT zone_id, AVG(fill_level_pct), MAX(alert_triggered)
            FROM sensor_logs
            WHERE zone_id = 'Z1'
            GROUP BY zone_id
        """).fetchall()
        latencies_ms.append((time.perf_counter() - q0) * 1000)

    # Compute P95 latency using direct integer-index selection on sorted list
    latencies_sorted = sorted(latencies_ms)
    p95 = latencies_sorted[int(0.95 * len(latencies_sorted)) - 1]

    # Print summary metrics
    print(f"Writes/sec: {N_ROWS / write_sec:.1f}")
    print(f"Avg query latency (ms): {sum(latencies_ms)/len(latencies_ms):.3f}")
    print(f"P95 query latency (ms): {p95:.3f}")

    conn.close()


if __name__ == "__main__":
    main()