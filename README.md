# Embedded Profiler

A lightweight **embedded communication diagnostics and profiling toolkit** for analyzing request/response timing across multiple transport layers such as **TCP, UART, SPI, and I2C**.

The tool captures protocol exchanges, timestamps events, correlates transactions, computes latency metrics, and generates structured traces and visualizations useful for debugging embedded systems.

---

# Features

## Multi‑Transport Support

The profiler supports multiple communication transports:

* TCP
* UART (Serial)
* SPI *(Linux hardware required)*
* I2C *(Linux hardware required)*

Each transport is implemented through a shared abstraction layer, allowing the rest of the analysis pipeline to remain transport‑agnostic.

---

## Event Capture

For every request/response interaction the profiler records:

* timestamp
* protocol
* direction (TX / RX)
* message type
* transaction ID
* payload
* raw hex representation
* status

This creates structured traces that can later be analyzed or replayed.

---

## Transaction Correlation

Captured events are correlated into transactions:

```
TX request
RX response
→ latency calculation
```

The system detects:

* timeouts
* malformed responses
* transaction ID mismatches
* transport errors

---

## Session Analysis

The profiler computes timing statistics including:

* average latency
* minimum latency
* maximum latency
* p95 latency
* timeout counts
* malformed responses
* mismatches

---

## CSV Export

Captured traces can be exported as CSV files.

Two datasets are produced:

### Raw Event CSV

Every TX/RX event:

```
timestamp,protocol,direction,message_type,transaction_id,payload,status
```

### Transaction CSV

Correlated request/response pairs:

```
transaction_id,latency,request_payload,response_payload,status
```

This allows analysis in tools like:

* Excel
* Pandas
* MATLAB
* R

---

## Timeline Visualization

The tool can generate visual timing graphs.

### Event Timeline

Shows TX and RX events over time to visualize:

* burst traffic
* communication gaps
* transport delays

### Latency Timeline

Displays latency per transaction to detect:

* jitter
* spikes
* drift

Outputs are saved as PNG files.

---

# Project Structure

```
embedded-profiler
│
├── app
│   ├── cli.py
│   ├── collector.py
│   ├── correlator.py
│   ├── analyzer.py
│   ├── report.py
│   ├── exporters.py
│   ├── timeline.py
│   ├── models.py
│   ├── parsers.py
│   └── transports
│        ├── tcp.py
│        ├── uart.py
│        ├── spi.py
│        └── i2c.py
│
├── simulator
│   └── fake_device.py
│
├── traces
│
├── pyproject.toml
└── README.md
```

---

# Installation

Create a virtual environment:

```
python -m venv .venv
```

Activate it.

Windows:

```
.venv\Scripts\activate
```

Linux / Mac:

```
source .venv/bin/activate
```

Install the project:

```
pip install -e .
```

---

# Dependencies

Main dependencies:

* pydantic
* typer
* pyserial
* matplotlib

Optional hardware dependencies:

```
pip install .[hardware]
```

which installs:

* spidev
* smbus2

---

# Running the Simulator

Start the fake TCP device:

```
python -m simulator.fake_device --host 127.0.0.1 --port 9000
```

The simulator responds to requests such as:

```
PING:<id>
```

with

```
PONG:<id>
```

---

# Capturing Traffic

Run a capture session:

```
python -m app.cli capture-tcp --host 127.0.0.1 --port 9000 --count 20
```

A trace file will be saved to:

```
traces/
```

Example:

```
tcp_20260311_120000.json
```

---

# Analyze a Trace

```
python -m app.cli analyze traces/tcp_20260311_120000.json
```

Example output:

```
Session Summary
---------------
Total requests: 20
Matched responses: 20
Timeouts: 0
Mismatches: 0
Malformed: 0
Errors: 0
Average latency: 15.2 ms
Min latency: 14.8 ms
Max latency: 16.1 ms
P95 latency: 15.9 ms
```

---

# Export CSV

```
python -m app.cli export-csv traces/tcp_20260311_120000.json
```

This generates:

```
_events.csv
_transactions.csv
```

---

# Generate Timeline Graphs

```
python -m app.cli timeline traces/tcp_20260311_120000.json
```

This produces:

```
_events_timeline.png
_latency_timeline.png
```

---

# Example Workflow

```
1. Start simulator
2. Capture session
3. Analyze trace
4. Export CSV
5. Generate timelines
```

---

# Future Improvements

Planned improvements include:

* protocol plugin architecture
* binary frame decoding
* passive trace import from logic analyzers
* interactive dashboards
* advanced statistical analysis

---

# License

MIT License

---

# Author

Joel Tchouke

Computer Engineering — Embedded Systems, Networking, and Cybersecurity
