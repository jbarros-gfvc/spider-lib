"""spider-lib: Biblioteca Python sem dependências externas para painéis eletrônicos Spider."""

from spider_lib.builder import MessageBuilder
from spider_lib.client import SpiderClient
from spider_lib.protocol import (
    ACK,
    CMD_OUT_QUICK_MESSAGE,
    CMD_QUICK_MESSAGE,
    CMD_SEND_CHAR,
    CMD_START_SENDING,
    CMD_STOP_SENDING,
    ETX,
    NAK,
    SOH,
    STX,
    Color,
    Cursor,
    Effect,
    Font,
    PreRecordedGraphic,
    Speed,
    build_frame,
    calculate_bcc,
    encode_text,
    parse_frame,
)
from spider_lib.quick_message import (
    build_out_quick_message_frame,
    build_quick_message_frame,
    format_quick_message_payload,
)
from spider_lib.transport import (
    BaseTransport,
    MockTransport,
    SerialTransport,
    SpiderCommunicationError,
    SpiderNakError,
    SpiderTimeoutError,
    StreamTransport,
    TCPTransport,
)

__all__ = [
    "ACK",
    "CMD_OUT_QUICK_MESSAGE",
    "CMD_QUICK_MESSAGE",
    "CMD_SEND_CHAR",
    "CMD_START_SENDING",
    "CMD_STOP_SENDING",
    "ETX",
    "NAK",
    # Protocolo
    "SOH",
    "STX",
    # Transporte
    "BaseTransport",
    "Color",
    "Cursor",
    "Effect",
    "Font",
    # Builder
    "MessageBuilder",
    "MockTransport",
    "PreRecordedGraphic",
    "SerialTransport",
    "Speed",
    # Cliente
    "SpiderClient",
    "SpiderCommunicationError",
    "SpiderNakError",
    "SpiderTimeoutError",
    "StreamTransport",
    "TCPTransport",
    "build_frame",
    "build_out_quick_message_frame",
    "build_quick_message_frame",
    "calculate_bcc",
    "encode_text",
    # QuickMessage
    "format_quick_message_payload",
    "parse_frame",
]

def main() -> None:
    print("spider-lib: Biblioteca para painéis Spider pronta para uso.")
