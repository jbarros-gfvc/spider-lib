"""Transporte TCP/IP nativo (sem dependências externas)."""

import contextlib
import socket
import time

from spider_lib.transport.base import (
    BaseTransport,
    SpiderCommunicationError,
    SpiderTimeoutError,
)


class TCPTransport(BaseTransport):
    """Comunicação com painel Spider via TCP/IP nativo socket."""

    def __init__(self, host: str, port: int, timeout: float = 3.0) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self._sock: socket.socket | None = None

    def connect(self) -> None:
        if self.is_connected():
            return
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            sock.connect((self.host, self.port))
            self._sock = sock
        except Exception as e:
            self._sock = None
            raise SpiderCommunicationError(f"Falha ao conectar TCP {self.host}:{self.port} -> {e}") from e

    def disconnect(self) -> None:
        if self._sock:
            with contextlib.suppress(OSError):
                self._sock.close()
            self._sock = None

    def is_connected(self) -> bool:
        return self._sock is not None

    def send(self, data: bytes) -> None:
        if not self._sock:
            raise SpiderCommunicationError("Transporte TCP não está conectado")
        try:
            self._sock.sendall(data)
        except Exception as e:
            raise SpiderCommunicationError(f"Erro ao enviar dados TCP: {e}") from e

    def receive(self, num_bytes: int, timeout: float | None = None) -> bytes:
        if not self._sock:
            raise SpiderCommunicationError("Transporte TCP não está conectado")
        
        effective_timeout = timeout if timeout is not None else self.timeout
        self._sock.settimeout(effective_timeout)
        
        received = bytearray()
        deadline = time.time() + effective_timeout

        while len(received) < num_bytes:
            remaining = deadline - time.time()
            if remaining <= 0:
                raise SpiderTimeoutError(f"Timeout aguardando {num_bytes} bytes via TCP")
            try:
                self._sock.settimeout(max(0.01, remaining))
                chunk = self._sock.recv(num_bytes - len(received))
                if not chunk:
                    break
                received.extend(chunk)
            except TimeoutError:
                raise SpiderTimeoutError("Timeout aguardando dados via TCP")
            except Exception as e:
                raise SpiderCommunicationError(f"Erro na recepção TCP: {e}") from e

        return bytes(received)
