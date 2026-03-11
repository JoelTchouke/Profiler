from __future__ import annotations

from typing import List

from app.models import TraceEvent, TransactionResult


def correlate_events(events: List[TraceEvent]) -> List[TransactionResult]:
    results: List[TransactionResult] = []
    rx_by_id: dict[str, TraceEvent] = {}

    for event in events:
        if event.direction == "rx" and event.transaction_id is not None:
            rx_by_id[event.transaction_id] = event

    for event in events:
        if event.direction != "tx":
            continue

        tx_id = event.transaction_id or "unknown"
        rx_event = rx_by_id.get(tx_id)

        if rx_event is None:
            results.append(
                TransactionResult(
                    transaction_id=tx_id,
                    request_timestamp=event.timestamp,
                    response_timestamp=None,
                    latency_s=None,
                    request_payload=event.payload,
                    response_payload=None,
                    status="timeout",
                )
            )
            continue

        latency = rx_event.timestamp - event.timestamp
        results.append(
            TransactionResult(
                transaction_id=tx_id,
                request_timestamp=event.timestamp,
                response_timestamp=rx_event.timestamp,
                latency_s=latency if latency >= 0 else None,
                request_payload=event.payload,
                response_payload=rx_event.payload,
                status=rx_event.status,
            )
        )

    return results