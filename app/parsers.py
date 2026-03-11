from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ParsedMessage:
    message_type: str
    transaction_id: str | None
    payload_text: str
    raw_hex: str
    status: str = "ok"


class SimpleColonParser:
    """
    Handles line-style request/response protocols such as:
        PING:123\n
        PONG:123\n
        READ_TEMP:77\n
        OK:77:24.1\n
    """

    def parse(self, payload: bytes) -> ParsedMessage:
        raw_hex = payload.hex()
        try:
            text = payload.decode("utf-8", errors="replace").strip()
        except Exception:
            return ParsedMessage("UNKNOWN", None, "", raw_hex, status="malformed")

        if not text:
            return ParsedMessage("EMPTY", None, "", raw_hex, status="timeout")

        parts = text.split(":")
        message_type = parts[0].strip() if parts else "UNKNOWN"
        transaction_id = parts[1].strip() if len(parts) >= 2 else None
        status = "ok"

        if not message_type:
            status = "malformed"
            message_type = "UNKNOWN"

        return ParsedMessage(message_type, transaction_id, text, raw_hex, status=status)