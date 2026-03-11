from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


class TraceEvent(BaseModel):
    timestamp: float = Field(..., description="Monotonic timestamp in seconds")
    source: str = Field(..., description="Where the event originated")
    protocol: str = Field(..., description="tcp/uart/spi/i2c")
    direction: Literal["tx", "rx"] = Field(..., description="Transmit or receive")
    message_type: str = Field(..., description="Semantic message type")
    transaction_id: Optional[str] = Field(default=None, description="Correlation ID")
    payload: str = Field(..., description="Human-readable payload representation")
    raw_hex: Optional[str] = Field(default=None, description="Optional raw bytes in hex")
    status: str = Field(default="ok", description="ok/timeout/malformed/mismatch/error")
    metadata: dict = Field(default_factory=dict, description="Transport-specific details")


class TransactionResult(BaseModel):
    transaction_id: str
    request_timestamp: float
    response_timestamp: Optional[float] = None
    latency_s: Optional[float] = None
    request_payload: str
    response_payload: Optional[str] = None
    protocol: str
    status: str = "ok"


class SessionSummary(BaseModel):
    total_requests: int
    matched_responses: int
    timeouts: int
    mismatches: int
    malformed: int
    errors: int
    avg_latency_s: Optional[float]
    min_latency_s: Optional[float]
    max_latency_s: Optional[float]
    p95_latency_s: Optional[float]