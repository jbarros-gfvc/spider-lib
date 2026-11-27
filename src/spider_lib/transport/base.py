"""Classe base e exceções para camada de transporte."""

import sys
import time
from abc import ABC, abstractmethod

if sys.version_info >= (3, 11):
    from typing import Self
else:
    from typing_extensions import Self

from spider_lib.protocol import ACK, NAK


class SpiderCommunicationError(Exception):
    """Erro geral de comunicação com o painel."""


class SpiderTimeoutError(SpiderCommunicationError):
    """Timeout aguardando resposta do painel."""


class SpiderNakError(SpiderCommunicationError):
    """Painel retornou NAK (mensagem rejeitada ou com erro)."""


class BaseTransport(ABC):
    """Interface abstrata de transporte para comunicação com painel Spider."""

    @abstractmethod
    def connect(self) -> None:
        """Abre a conexão de transporte."""

    @abstractmethod
    def disconnect(self) -> None:
        """Fecha a conexão de transporte."""

    @abstractmethod
    def is_connected(self) -> bool:
        """Indica se a conexão está aberta."""

    @abstractmethod
    def send(self, data: bytes) -> None:
        """Envia bytes brutos."""

    @abstractmethod
    def receive(self, num_bytes: int, timeout: float | None = None) -> bytes:
        """Recebe exatamente num_bytes ou até timeout."""

    def send_frame(self, frame: bytes, timeout: float = 3.0, retries: int = 2) -> bool:
        """Envia quadro de comunicação e aguarda confirmação ACK (0x06).

        Se receber NAK (0x15) ou timeout, tenta novamente até o limite de retries.
        Retorna True para ACK. Levanta exceção em caso de falha persistente.
        """
        if not self.is_connected():
            self.connect()

        last_err: Exception | None = None

        for attempt in range(retries + 1):
            try:
                self.send(frame)
                resp = self.receive(1, timeout=timeout)
                if not resp:
                    raise SpiderTimeoutError(f"Sem resposta do painel na tentativa {attempt + 1}")
                byte_val = resp[0]
                if byte_val == ACK:
                    return True
                elif byte_val == NAK:
                    raise SpiderNakError("Painel retornou NAK (0x15)")
                else:
                    raise SpiderCommunicationError(f"Resposta inesperada: 0x{byte_val:02X}")
            except SpiderCommunicationError as err:
                last_err = err
                if attempt < retries:
                    time.sleep(0.1)
                    continue

        if last_err:
            raise last_err
        return False

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.disconnect()
