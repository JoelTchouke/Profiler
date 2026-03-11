from __future__ import annotations

import socket

from app.transports.base import BaseTransport


class TCPTransport(BaseTransport):
    protocol_name = "tcp"

    def __init__(self, host: str, port: int, timeout_s: float = 1.0):
        self.host = host
        self.port = port
        self.timeout_s = timeout_s
        self.sock: socket.socket | None = None

    def open(self) -> None:
        self.sock = socket.create_connection((self.host, self.port), timeout=self.timeout_s)
        self.sock.settimeout(self.timeout_s)

    def close(self) -> None:
        if self.sock is not None:
            self.sock.close()
            self.sock = None

    def send(self, payload: bytes) -> None:
        if self.sock is None:
            raise RuntimeError("TCP transport not open")
        self.sock.sendall(payload)

    def receive(self) -> bytes:
        if self.sock is None:
            raise RuntimeError("TCP transport not open")
        return self.sock.recv(4096)