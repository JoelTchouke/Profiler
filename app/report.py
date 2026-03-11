from __future__ import annotations

from app.models import SessionSummary


def format_seconds(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value * 1000:.3f} ms"


def render_summary(summary: SessionSummary) -> str:
    lines = [
        "Session Summary",
        "---------------",
        f"Total requests:     {summary.total_requests}",
        f"Matched responses:  {summary.matched_responses}",
        f"Timeouts:           {summary.timeouts}",
        f"Mismatches:         {summary.mismatches}",
        f"Malformed:          {summary.malformed}",
        f"Errors:             {summary.errors}",
        f"Average latency:    {format_seconds(summary.avg_latency_s)}",
        f"Min latency:        {format_seconds(summary.min_latency_s)}",
        f"Max latency:        {format_seconds(summary.max_latency_s)}",
        f"P95 latency:        {format_seconds(summary.p95_latency_s)}",
    ]
    return "\n".join(lines)