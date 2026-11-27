"""Cliente de alto nível para operação do painel Spider."""


import sys

if sys.version_info >= (3, 11):
    from typing import Self
else:
    from typing_extensions import Self

from spider_lib.builder import MessageBuilder
from spider_lib.protocol import (
    CMD_QUICK_MESSAGE,
    Effect,
    build_frame,
)
from spider_lib.quick_message import (
    build_out_quick_message_frame,
    format_quick_message_payload,
)
from spider_lib.transport.base import BaseTransport
from spider_lib.transport.serial import SerialTransport
from spider_lib.transport.tcp import TCPTransport


class SpiderClient:
    """Cliente para envio de comandos e mensagens a painéis Spider."""

    def __init__(self, transport: BaseTransport, default_dest: int = 1) -> None:
        self.transport = transport
        self.default_dest = default_dest

    @classmethod
    def tcp(
        cls,
        host: str,
        port: int,
        default_dest: int = 1,
        timeout: float = 3.0,
    ) -> "SpiderClient":
        """Instancia cliente utilizando conexão TCP/IP nativa."""
        transport = TCPTransport(host=host, port=port, timeout=timeout)
        return cls(transport=transport, default_dest=default_dest)

    @classmethod
    def serial(
        cls,
        port: str,
        baudrate: int = 4800,
        default_dest: int = 1,
        timeout: float = 3.0,
    ) -> "SpiderClient":
        """Instancia cliente utilizando conexão serial RS-232/RS-485 nativa."""
        transport = SerialTransport(port=port, baudrate=baudrate, timeout=timeout)
        return cls(transport=transport, default_dest=default_dest)

    def connect(self) -> None:
        """Abre a conexão no transporte configurado."""
        self.transport.connect()

    def disconnect(self) -> None:
        """Encerra a conexão no transporte."""
        self.transport.disconnect()

    def send_frame(
        self,
        cmd: int,
        payload: bytes = b"",
        dest: int | None = None,
        retries: int = 2,
    ) -> bool:
        """Envia um quadro arbitrário e aguarda ACK."""
        target_dest = self.default_dest if dest is None else dest
        frame = build_frame(dest=target_dest, cmd=cmd, payload=payload)
        return self.transport.send_frame(frame, retries=retries)

    def send_quick_message(
        self,
        content: str | bytes | MessageBuilder,
        duration_seconds: int = 0,
        dest: int | None = None,
        retries: int = 2,
    ) -> bool:
        """Envia uma mensagem rápida (QuickMessage, CMD 0x82).

        content: texto (com acentos automáticos), bytes ou MessageBuilder.
        duration_seconds: 0 para permanente, ou 1 a 207 segundos.
        """
        target_dest = self.default_dest if dest is None else dest
        if isinstance(content, MessageBuilder):
            body = content.build()
        else:
            body = content

        payload = format_quick_message_payload(body, duration_seconds=duration_seconds)
        frame = build_frame(dest=target_dest, cmd=CMD_QUICK_MESSAGE, payload=payload)
        return self.transport.send_frame(frame, retries=retries)

    def cancel_quick_message(self, dest: int | None = None, retries: int = 2) -> bool:
        """Encerra mensagem rápida e restaura programação normal (CMD 0x83)."""
        target_dest = self.default_dest if dest is None else dest
        frame = build_out_quick_message_frame(dest=target_dest)
        return self.transport.send_frame(frame, retries=retries)

    def set_relay(self, active: bool, dest: int | None = None) -> bool:
        """Liga ou desliga o relé do painel via QuickMessage rápida."""
        cmd_byte = Effect.BEEP_RELAY_ON if active else Effect.RELAY_OFF
        builder = MessageBuilder().effect(cmd_byte)
        return self.send_quick_message(builder, duration_seconds=1, dest=dest)

    def __enter__(self) -> Self:
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.disconnect()
