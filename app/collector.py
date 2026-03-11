from __future__ import annotations

import json
import socket
import time
import uuid
from pathlib import Path
from typing import List

from app.models import TraceEvent


def parse_message_type(payload: str) -> str:
    if ":" in payload:
        return payload.split(":", 1)[0]
    return payload.strip()


def parse_transaction_id(payload: str) -> str | None:
    parts = payload.strip().split(":")
    if len(parts) >= 2:
        return parts[1]
    return None


def ensure_trace_dir(trace_dir: str | Path) -> Path:
    path = Path(trace_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_trace(events: List[TraceEvent], output_path: str | Path) -> Path:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps([event.model_dump() for event in events], indent=2),
        encoding="utf-8",
    )
    return output_path


def load_trace(path: str | Path) -> List[TraceEvent]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    return [TraceEvent(**item) for item in raw]


def capture_session(
    host: str,
    port: int,
    count: int = 10,
    timeout_s: float = 1.0,
) -> List[TraceEvent]:
    events: List[TraceEvent] = []

    with socket.create_connection((host, port), timeout=timeout_s) as sock:
        sock.settimeout(timeout_s)

        for _ in range(count):
            transaction_id = str(uuid.uuid4())[:8]
            request = f"PING:{transaction_id}\n"

            tx_timestamp = time.perf_counter()
            sock.sendall(request.encode("utf-8"))

            events.append(
                TraceEvent(
                    timestamp=tx_timestamp,
                    source="host",
                    protocol="tcp",
                    direction="tx",
                    message_type=parse_message_type(request.strip()),
                    transaction_id=transaction_id,
                    payload=request.strip(),
                    status="ok",
                )
            )

            try:
                response_bytes = sock.recv(1024)
                rx_timestamp = time.perf_counter()

                if not response_bytes:
                    events.append(
                        TraceEvent(
                            timestamp=rx_timestamp,
                            source="host",
                            protocol="tcp",
                            direction="rx",
                            message_type="NO_DATA",
                            transaction_id=transaction_id,
                            payload="",
                            status="timeout",
                        )
                    )
                    continue

                response = response_bytes.decode("utf-8").strip()
                rx_tid = parse_transaction_id(response)
                status = "ok"

                if not response.startswith("PONG:"):
                    status = "malformed"
                elif rx_tid != transaction_id:
                    status = "mismatch"

                events.append(
                    TraceEvent(
                        timestamp=rx_timestamp,
                        source="host",
                        protocol="tcp",
                        direction="rx",
                        message_type=parse_message_type(response),
                        transaction_id=rx_tid,
                        payload=response,
                        status=status,
                    )
                )

            except socket.timeout:
                timeout_timestamp = time.perf_counter()
                events.append(
                    TraceEvent(
                        timestamp=timeout_timestamp,
                        source="host",
                        protocol="tcp",
                        direction="rx",
                        message_type="TIMEOUT",
                        transaction_id=transaction_id,
                        payload="",
                        status="timeout",
                    )
                )

    return events