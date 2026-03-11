from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Iterable

from app.models import TraceEvent
from app.parsers import SimpleColonParser
from app.transports.base import BaseTransport


DEFAULT_PARSER = SimpleColonParser()


def save_trace(events: list[TraceEvent], output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps([event.model_dump() for event in events], indent=2),
        encoding="utf-8",
    )
    return output_path


def load_trace(path: str | Path) -> list[TraceEvent]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [TraceEvent(**item) for item in raw]


def capture_session(
    transport: BaseTransport,
    request_factory,
    count: int = 10,
    parser: SimpleColonParser = DEFAULT_PARSER,
) -> list[TraceEvent]:
    events: list[TraceEvent] = []

    with transport:
        for _ in range(count):
            transaction_id = str(uuid.uuid4())[:8]
            request_bytes = request_factory(transaction_id)

            tx_parsed = parser.parse(request_bytes)
            tx_timestamp = time.perf_counter()
            transport.send(request_bytes)

            events.append(
                TraceEvent(
                    timestamp=tx_timestamp,
                    source="host",
                    protocol=transport.protocol_name,
                    direction="tx",
                    message_type=tx_parsed.message_type,
                    transaction_id=transaction_id,
                    payload=tx_parsed.payload_text,
                    raw_hex=tx_parsed.raw_hex,
                    status="ok",
                    metadata={},
                )
            )

    return events