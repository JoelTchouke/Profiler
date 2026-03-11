from __future__ import annotations

import math

from app.models import SessionSummary, TransactionResult


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    if len(values) == 1:
        return values[0]

    values = sorted(values)
    k = (len(values) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)

    if f == c:
        return values[int(k)]

    d0 = values[f] * (c - k)
    d1 = values[c] * (k - f)
    return d0 + d1


def summarize_transactions(results: list[TransactionResult]) -> SessionSummary:
    latencies = [r.latency_s for r in results if r.latency_s is not None and r.status == "ok"]
    timeouts = sum(1 for r in results if r.status == "timeout")
    mismatches = sum(1 for r in results if r.status == "mismatch")
    malformed = sum(1 for r in results if r.status == "malformed")
    errors = sum(1 for r in results if r.status == "error")
    matched = sum(1 for r in results if r.status == "ok" and r.response_timestamp is not None)

    avg_latency = sum(latencies) / len(latencies) if latencies else None
    min_latency = min(latencies) if latencies else None
    max_latency = max(latencies) if latencies else None
    p95_latency = percentile(latencies, 0.95) if latencies else None

    return SessionSummary(
        total_requests=len(results),
        matched_responses=matched,
        timeouts=timeouts,
        mismatches=mismatches,
        malformed=malformed,
        errors=errors,
        avg_latency_s=avg_latency,
        min_latency_s=min_latency,
        max_latency_s=max_latency,
        p95_latency_s=p95_latency,
    )