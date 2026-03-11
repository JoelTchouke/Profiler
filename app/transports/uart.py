from __future__ import annotations

import serial

from app.transports.base import BaseTransport

class UARTTransport(BaseTransport):
    protocol_name = "uart"
    def __init__(self, port: str, baudrate: int = 115200, timeout_s: float = 1.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout_s = timeout_s
        self.ser: serial.Serial | None = None

    def open(self) -> None:
        self.ser = serial.Serial(self.port, self.baudrate, timeout=self.timeout_s)

    def close(self) -> None:
        if self.ser is not None:
            self.ser.close()
            self.ser = None

    def send(self, payload: bytes) -> None:
        if self.ser is None:
            raise RuntimeError("UART transport not open")
        self.ser.write(payload)
        self.ser.flush()

    def receive(self) -> bytes:
        if self.ser is None:
            raise RuntimeError("UART transport not open")
        return self.ser.readline()