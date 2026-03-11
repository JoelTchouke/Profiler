from __future__ import annotations

from datetime import datetime

import typer

from app.analyzer import summarize_transactions
from app.collector import capture_session, load_trace, save_trace
from app.correlator import correlate_events
from app.framing import make_ping_request
from app.report import render_summary
from app.transports.i2c import I2CTransport
from app.transports.spi import SPITransport
from app.transports.tcp import TCPTransport
from app.transports.uart import UARTTransport
from app.exporters import export_events_csv, export_transactions_csv
from app.timeline import save_event_timeline, save_latency_timeline

app = typer.Typer(help="Multi-transport embedded protocol profiler")


@app.command()
def capture_tcp(
    host: str = typer.Option("127.0.0.1"),
    port: int = typer.Option(9000),
    count: int = typer.Option(10),
    timeout: float = typer.Option(1.0),
    out: str = typer.Option(""),
) -> None:
    transport = TCPTransport(host=host, port=port, timeout_s=timeout)
    events = capture_session(transport=transport, request_factory=make_ping_request, count=count)
    if not out:
        out = f"traces/tcp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_trace(events, out)
    typer.echo(f"Saved trace to: {out}")


@app.command()
def capture_uart(
    port: str = typer.Option(..., help="Serial device, e.g. COM3 or /dev/ttyUSB0"),
    baudrate: int = typer.Option(115200),
    count: int = typer.Option(10),
    timeout: float = typer.Option(1.0),
    out: str = typer.Option(""),
) -> None:
    transport = UARTTransport(port=port, baudrate=baudrate, timeout_s=timeout)
    events = capture_session(transport=transport, request_factory=make_ping_request, count=count)
    if not out:
        out = f"traces/uart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_trace(events, out)
    typer.echo(f"Saved trace to: {out}")


@app.command()
def capture_spi(
    bus: int = typer.Option(0),
    device: int = typer.Option(0),
    speed_hz: int = typer.Option(500000),
    mode: int = typer.Option(0),
    count: int = typer.Option(10),
    out: str = typer.Option(""),
) -> None:
    transport = SPITransport(bus=bus, device=device, speed_hz=speed_hz, mode=mode)
    events = capture_session(transport=transport, request_factory=make_ping_request, count=count)
    if not out:
        out = f"traces/spi_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_trace(events, out)
    typer.echo(f"Saved trace to: {out}")


@app.command()
def capture_i2c(
    bus_num: int = typer.Option(1),
    address: str = typer.Option(..., help="7-bit device address, e.g. 0x48"),
    response_len: int = typer.Option(16),
    count: int = typer.Option(10),
    out: str = typer.Option(""),
) -> None:
    transport = I2CTransport(bus_num=bus_num, address=int(address, 16), response_len=response_len)
    events = capture_session(transport=transport, request_factory=make_ping_request, count=count)
    if not out:
        out = f"traces/i2c_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    save_trace(events, out)
    typer.echo(f"Saved trace to: {out}")


@app.command()
def analyze(trace: str) -> None:
    events = load_trace(trace)
    results = correlate_events(events)
    summary = summarize_transactions(results)
    typer.echo(render_summary(summary))

@app.command()
def export_csv(
    trace: str = typer.Argument(..., help="Path to JSON trace file"),
    out_events: str = typer.Option("", help="Output CSV for raw events"),
    out_transactions: str = typer.Option("", help="Output CSV for correlated transactions"),
) -> None:
    events = load_trace(trace)
    results = correlate_events(events)

    if not out_events:
        out_events = trace.replace(".json", "_events.csv")
    if not out_transactions:
        out_transactions = trace.replace(".json", "_transactions.csv")

    export_events_csv(events, out_events)
    export_transactions_csv(results, out_transactions)
    typer.echo(f"Saved events CSV to: {out_events}")
    typer.echo(f"Saved transactions CSV to: {out_transactions}")


@app.command()
def timeline(
    trace: str = typer.Argument(..., help="Path to JSON trace file"),
    out_events_png: str = typer.Option("", help="Output PNG for TX/RX event timeline"),
    out_latency_png: str = typer.Option("", help="Output PNG for latency timeline"),
) -> None:
    events = load_trace(trace)
    results = correlate_events(events)

    if not out_events_png:
        out_events_png = trace.replace(".json", "_events_timeline.png")
    if not out_latency_png:
        out_latency_png = trace.replace(".json", "_latency_timeline.png")

    save_event_timeline(events, out_events_png)
    save_latency_timeline(results, out_latency_png)
    typer.echo(f"Saved event timeline to: {out_events_png}")
    typer.echo(f"Saved latency timeline to: {out_latency_png}")

if __name__ == "__main__":
    app()