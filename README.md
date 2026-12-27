# SEG2102 IoT Sensor Stream DBMS Benchmark

Performance comparison of storage and querying for smart city IoT sensor streams (synthetic ESP32-style waste fill-level and alert logs) across a NoSQL time-series DBMS and a relational baseline.

## Repository Structure
- `benchmarks/run_sqlite_baseline.py`: SQLite relational baseline benchmark (100,000 rows, batch size 5,000)
- `benchmarks/run_mongodb_timeseries.py`: MongoDB Atlas M0 time-series benchmark script (100,000 rows)
- `benchmarks/plot_results.py`: Visualization script generating throughput and latency charts from CSV results
- `results/benchmark_summary.csv`: Aggregated benchmark metrics for SQLite and MongoDB Time-Series
- `data/`: Synthetic data generation scripts / samples
- `figures/`: Exported benchmark charts
- `requirements.txt`: Python dependencies

## Setup & Run (PyCharm)
1. Install dependencies:
   ```powershell
   & "C:\Users\leeSW\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m pip install -r requirements.txt

2. Run SQLite baseline:
   ```powershell
   & "C:\Users\leeSW\AppData\Local\Python\pythoncore-3.14-64\python.exe" benchmarks/run_sqlite_baseline.py
   
## Benchmark Results (100,000 Rows)

- Environment: SQLite local baseline vs. MongoDB Atlas M0 Time-Series (`Cluster0`, network/TLS overhead included)

| DBMS | Rows | Writes / sec | Avg Query Latency (ms) | P95 Query Latency (ms) |
| :--- | ---: | ---: | ---: | ---: |
| SQLite (Baseline) | 100,000 | 400,771.7 | 11.601 | 11.955 |
| MongoDB Time-Series | 100,000 | 1,165.8 | 41.564 | 59.952 |

### Visualizations
- ![Write Throughput](figures/write_throughput.png)
- ![Query Latency](figures/query_latency.png)

## Summary of Results & Limitations
Based on the recorded outputs in this repository, SQLite achieved approximately 343.8x higher write throughput than MongoDB time-series, while MongoDB's average and P95 query latencies were approximately 3.58x and 5.01x higher, respectively.

> **Note:** These figures are indicative only. Because the two benchmarks differ in query logic, data generation seeding, P95 calculation method, and deployment configuration (and the MongoDB script embeds fixed SQLite baseline constants), they should not be treated as a controlled comparison of intrinsic database performance.