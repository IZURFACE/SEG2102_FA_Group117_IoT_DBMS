# SEG2102_FA_Group117_IoT_DBMS
# SEG2102 IoT Sensor Stream DBMS Benchmark

Comparison of time-series / NoSQL ingestion and query latency against a relational baseline using synthetic ESP32-style waste fill-level logs.

## Setup (PyCharm)
1. Create a virtual environment and install dependencies:
   `pip install -r requirements.txt`
2. Run SQLite baseline:
   `python benchmarks/run_sqlite_baseline.py`
