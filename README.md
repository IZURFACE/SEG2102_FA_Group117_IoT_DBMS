# SEG2102 IoT Sensor Stream DBMS Benchmark

Performance comparison of storage and querying for smart city IoT sensor streams (synthetic ESP32-style waste fill-level and alert logs) across a NoSQL time-series DBMS and a relational baseline.

## Repository Structure
- `benchmarks/run_sqlite_baseline.py`: SQLite relational baseline benchmark (100,000 rows, batch size 5,000)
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