from __future__ import annotations

import csv
import json
from pathlib import Path

from app.models import TraceEvent, TransactionResult


def export_events_csv(events: list[TraceEvent], output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "timestamp",
        "source",
        "protocol",
        "direction",
        "message_type",
        "transaction_id",
        "payload",
        "raw_hex",
        "status",
        "metadata",
    ]

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for event in events:
            row = event.model_dump()
            row["metadata"] = json.dumps(row.get("metadata", {}), ensure_ascii=False)
            writer.writerow(row)

    return output_path


def export_transactions_csv(results: list[TransactionResult], output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "transaction_id",
        "protocol",
        "request_timestamp",
        "response_timestamp",
        "latency_s",
        "request_payload",
        "response_payload",
        "status",
    ]

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for result in results:
            writer.writerow(result.model_dump())

    return output_path