"""Camada de transporte de rede e serial sem dependências externas."""

from spider_lib.transport.base import (
    BaseTransport,
    SpiderCommunicationError,
    SpiderNakError,
    SpiderTimeoutError,
)
from spider_lib.transport.mock import MockTransport
from spider_lib.transport.serial import SerialTransport
from spider_lib.transport.stream import StreamTransport
from spider_lib.transport.tcp import TCPTransport

__all__ = [
    "BaseTransport",
    "MockTransport",
    "SerialTransport",
    "SpiderCommunicationError",
    "SpiderNakError",
    "SpiderTimeoutError",
    "StreamTransport",
    "TCPTransport",
]
