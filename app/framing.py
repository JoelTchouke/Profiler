from __future__ import annotations


def make_ping_request(transaction_id: str) -> bytes:
    return f"PING:{transaction_id}\n".encode("utf-8")