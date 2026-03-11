from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class TraceEvent(BaseModel):
    timestamp: float = Field(..., description="Monotonic timestamp in seconds")
    source: str = Field(..., description="Where the event originated, e.g. host or device")
    protocol: str = Field(..., description="Transport protocol, e.g. tcp")
    direction: Literal["tx", "rx"] = Field(..., description="Transmit or receive")
    message_type: str = Field(..., description="Semantic message type, e.g. PING/PONG")
    transaction_id: Optional[str] = Field(default=None, description="Correlation ID")
    payload: str = Field(..., description="Raw payload string")
    status: str = Field(default="ok", description="ok / timeout / malformed / mismatch")


class TransactionResult(BaseModel):
    transaction_id: str
    request_timestamp: float
    response_timestamp: Optional[float] = None
    latency_s: Optional[float] = None
    request_payload: str
    response_payload: Optional[str] = None
    status: str = "ok"


class SessionSummary(BaseModel):
    total_requests: int
    matched_responses: int
    timeouts: int
    mismatches: int
    malformed: int
    avg_latency_s: Optional[float]
    min_latency_s: Optional[float]
    max_latency_s: Optional[float]
    p95_latency_s: Optional[float]