from __future__ import annotations

from datetime import datetime
from pathlib import Path

import typer

from app.analyzer import summarize_transactions
from app.collector import capture_session, load_trace, save_trace
from app.correlator import correlate_events
from app.report import render_summary

app = typer.Typer(help="Minimal embedded protocol profiler CLI")


@app.command()
def capture(
    host: str = typer.Option("127.0.0.1", help="Target host"),
    port: int = typer.Option(9000, help="Target port"),
    count: int = typer.Option(10, help="Number of requests to send"),
    timeout: float = typer.Option(1.0, help="Socket timeout in seconds"),
    out: str = typer.Option("", help="Trace JSON output path"),
) -> None:
    events = capture_session(host=host, port=port, count=count, timeout_s=timeout)

    if not out:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out = f"traces/session_{timestamp}.json"

    output_path = save_trace(events, out)
    typer.echo(f"Saved trace to: {output_path}")


@app.command()
def analyze(
    trace: str = typer.Argument(..., help="Path to JSON trace file"),
) -> None:
    events = load_trace(trace)
    results = correlate_events(events)
    summary = summarize_transactions(results)
    typer.echo(render_summary(summary))


if __name__ == "__main__":
    app()