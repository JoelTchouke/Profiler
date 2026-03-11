from __future__ import annotations

from app.transports.base import BaseTransport

try:
    from smbus2 import SMBus, i2c_msg
except ImportError:  # pragma: no cover
    SMBus = None
    i2c_msg = None


class I2CTransport(BaseTransport):
    protocol_name = "i2c"

    def __init__(self, bus_num: int, address: int, response_len: int = 16):
        self.bus_num = bus_num
        self.address = address
        self.response_len = response_len
        self.bus = None
        self._last_rx: bytes = b""

    def open(self) -> None:
        if SMBus is None or i2c_msg is None:
            raise RuntimeError("smbus2 is not installed. Install it on Linux to use I2C.")
        self.bus = SMBus(self.bus_num)

    def close(self) -> None:
        if self.bus is not None:
            self.bus.close()
            self.bus = None

    def send(self, payload: bytes) -> None:
        if self.bus is None:
            raise RuntimeError("I2C transport not open")
        write_msg = i2c_msg.write(self.address, payload)
        read_msg = i2c_msg.read(self.address, self.response_len)
        self.bus.i2c_rdwr(write_msg, read_msg)
        self._last_rx = bytes(read_msg)

    def receive(self) -> bytes:
        return self._last_rx