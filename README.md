# Embedded Profiler MVP

A minimal embedded protocol profiling toolkit that:

- sends `PING:<id>` requests to a local TCP simulator
- receives `PONG:<id>` responses
- timestamps TX and RX events
- saves structured trace events to JSON
- correlates request/response pairs
- computes latency and timeout statistics

## Install

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]