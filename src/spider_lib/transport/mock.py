"""Transporte simulado em memória para testes unitários."""


import contextlib

from spider_lib.protocol import ACK, NAK, parse_frame
from spider_lib.transport.base import BaseTransport, SpiderTimeoutError


class MockTransport(BaseTransport):
    """Transporte fake que valida frames recebidos e emite ACK/NAK."""

    def __init__(self, should_fail: bool = False, timeout_simulate: bool = False) -> None:
        self.should_fail = should_fail
        self.timeout_simulate = timeout_simulate
        self._connected = False
        self.sent_data: list[bytes] = []
        self.received_frames: list[tuple[int, int, bytes]] = []

    def connect(self) -> None:
        self._connected = True

    def disconnect(self) -> None:
        self._connected = False

    def is_connected(self) -> bool:
        return self._connected

    def send(self, data: bytes) -> None:
        if not self._connected:
            raise RuntimeError("MockTransport não está conectado")
        self.sent_data.append(data)
        # Tenta parsear frame
        with contextlib.suppress(ValueError):
            dest, cmd, payload = parse_frame(data)
            self.received_frames.append((dest, cmd, payload))

    def receive(self, num_bytes: int, timeout: float | None = None) -> bytes:
        if not self._connected:
            raise RuntimeError("MockTransport não está conectado")
        if self.timeout_simulate:
            raise SpiderTimeoutError("Simulated timeout")
        if self.should_fail:
            return bytes([NAK])
        return bytes([ACK])
