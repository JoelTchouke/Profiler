from __future__ import annotations

from abc import ABC, abstractmethod


class BaseTransport(ABC):
    protocol_name: str = "unknown"

    @abstractmethod
    def open(self) -> None:
        pass

    @abstractmethod
    def close(self) -> None:
        pass

    @abstractmethod
    def send(self, payload: bytes) -> None:
        pass

    @abstractmethod
    def receive(self) -> bytes:
        pass

    def __enter__(self):
        self.open()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()