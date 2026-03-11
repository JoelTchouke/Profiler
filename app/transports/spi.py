from __future__ import annotations

from app.transports.base import BaseTransport

try:
    import spidev
except ImportError:  # pragma: no cover
    spidev = None


class SPITransport(BaseTransport):
    protocol_name = "spi"

    def __init__(self, bus: int, device: int, speed_hz: int = 500000, mode: int = 0, response_len: int = 16):
        self.bus = bus
        self.device = device
        self.speed_hz = speed_hz
        self.mode = mode
        self.response_len = response_len
        self.spi = None
        self._last_rx: bytes = b""

    def open(self) -> None:
        if spidev is None:
            raise RuntimeError("spidev is not installed. Install it on Linux/Raspberry Pi to use SPI.")
        self.spi = spidev.SpiDev()
        self.spi.open(self.bus, self.device)
        self.spi.max_speed_hz = self.speed_hz
        self.spi.mode = self.mode

    def close(self) -> None:
        if self.spi is not None:
            self.spi.close()
            self.spi = None

    def send(self, payload: bytes) -> None:
        if self.spi is None:
            raise RuntimeError("SPI transport not open")
        rx = self.spi.xfer2(list(payload))
        self._last_rx = bytes(rx)

    def receive(self) -> bytes:
        return self._last_rx