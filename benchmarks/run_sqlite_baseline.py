# benchmarks/run_sqlite_baseline.py
import random
import sqlite3
import time
from datetime import datetime, timedelta, timezone

DB_PATH = "iot_baseline.db"
N_ROWS = 100_000
BATCH_SIZE = 5_000

def generate_rows(n: int):
    start = datetime.now(timezone.utc) - timedelta(days=7)
    zones = ["Z1", "Z2", "Z3", "Z4"]
    rows = []
    for i in range(n):
        ts = (start + timedelta(seconds=i)).isoformat()
        device_id = f"esp32_{(i % 50):02d}"
        zone_id = zones[i % len(zones)]
        fill_level = round(random.uniform(5.0, 98.0), 2)
        distance_cm = round(max(2.0, 120.0 - fill_level), 2)
        alert = 1 if fill_level >= 85.0 else 0
        rows.append((ts, device_id, zone_id, fill_level, distance_cm, alert))
    return rows

def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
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
    cur.execute("CREATE INDEX idx_zone_ts ON sensor_logs(zone_id, ts)")
    conn.commit()

    rows = generate_rows(N_ROWS)

    t0 = time.perf_counter()
    for i in range(0, len(rows), BATCH_SIZE):
        cur.executemany(
            "INSERT INTO sensor_logs VALUES (?, ?, ?, ?, ?, ?)",
            rows[i : i + BATCH_SIZE],
        )
        conn.commit()
    write_sec = time.perf_counter() - t0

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

    latencies_sorted = sorted(latencies_ms)
    p95 = latencies_sorted[int(0.95 * len(latencies_sorted)) - 1]
    print(f"Writes/sec: {N_ROWS / write_sec:.1f}")
    print(f"Avg query latency (ms): {sum(latencies_ms)/len(latencies_ms):.3f}")
    print(f"P95 query latency (ms): {p95:.3f}")
    conn.close()

if __name__ == "__main__":
    main()