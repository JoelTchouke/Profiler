from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from app.models import TraceEvent, TransactionResult


def _ensure_parent(output_path: str | Path) -> Path:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def save_latency_timeline(results: list[TransactionResult], output_path: str | Path) -> Path:
    output_path = _ensure_parent(output_path)

    ok_results = [r for r in results if r.latency_s is not None and r.status == "ok"]
    x = list(range(1, len(ok_results) + 1))
    y = [r.latency_s * 1000.0 for r in ok_results]

    plt.figure(figsize=(10, 4.8))
    plt.plot(x, y, marker="o", linewidth=1)
    plt.xlabel("Transaction Index")
    plt.ylabel("Latency (ms)")
    plt.title("Latency Timeline")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()

    return output_path


def save_event_timeline(events: list[TraceEvent], output_path: str | Path) -> Path:
    output_path = _ensure_parent(output_path)

    if not events:
        plt.figure(figsize=(10, 2.5))
        plt.title("Event Timeline")
        plt.text(0.5, 0.5, "No events to display", ha="center", va="center")
        plt.tight_layout()
        plt.savefig(output_path, dpi=160)
        plt.close()
        return output_path

    start = min(event.timestamp for event in events)
    tx_x = [event.timestamp - start for event in events if event.direction == "tx"]
    rx_x = [event.timestamp - start for event in events if event.direction == "rx"]
    tx_y = [1] * len(tx_x)
    rx_y = [0] * len(rx_x)

    plt.figure(figsize=(11, 3.8))
    if tx_x:
        plt.scatter(tx_x, tx_y, marker="|", s=500)
    if rx_x:
        plt.scatter(rx_x, rx_y, marker="|", s=500)

    plt.yticks([0, 1], ["RX", "TX"])
    plt.xlabel("Time Since Start (s)")
    plt.title("TX/RX Event Timeline")
    plt.grid(True, axis="x", alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=160)
    plt.close()

    return output_path