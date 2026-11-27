"""Transporte genérico baseado em objetos stream (ex: io.BytesIO, serial.Serial)."""

import contextlib
from typing import Any

from spider_lib.transport.base import (
    BaseTransport,
    SpiderCommunicationError,
    SpiderTimeoutError,
)


class StreamTransport(BaseTransport):
    """Transporte para qualquer objeto que implemente read() e write()."""

    def __init__(self, stream: Any) -> None:
        self.stream = stream
        self._connected = True

    def connect(self) -> None:
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False
        if hasattr(self.stream, "close"):
            with contextlib.suppress(OSError):
                self.stream.close()

    def is_connected(self) -> bool:
        return self._connected

    def send(self, data: bytes) -> None:
        if not self._connected:
            raise SpiderCommunicationError("Stream não conectado")
        try:
            self.stream.write(data)
            if hasattr(self.stream, "flush"):
                self.stream.flush()
        except Exception as e:
            raise SpiderCommunicationError(f"Erro ao escrever no stream: {e}") from e

    def receive(self, num_bytes: int, timeout: float | None = None) -> bytes:
        if not self._connected:
            raise SpiderCommunicationError("Stream não conectado")
        try:
            buf = self.stream.read(num_bytes)
            if len(buf) < num_bytes:
                raise SpiderTimeoutError(f"Stream leu apenas {len(buf)} de {num_bytes} bytes")
            return bytes(buf)
        except Exception as e:
            if isinstance(e, SpiderTimeoutError):
                raise
            raise SpiderCommunicationError(f"Erro ao ler do stream: {e}") from e
