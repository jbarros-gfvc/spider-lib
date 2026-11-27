"""Utilitários para montagem de mensagens rápidas (QuickMessage)."""


from spider_lib.protocol import (
    CMD_OUT_QUICK_MESSAGE,
    CMD_QUICK_MESSAGE,
    MAX_PAYLOAD_SIZE,
    build_frame,
    encode_text,
)


def format_quick_message_payload(content: str | bytes, duration_seconds: int = 0) -> bytes:
    """Formata payload de QuickMessage.

    duration_seconds: 0 = permanente (byte 0x30).
    Cada incremento acima de 0x30 adiciona ~1 segundo (máx 0xFF = 207s).
    Tamanho total não pode exceder 240 bytes (1 byte cabeçalho + até 239 de conteúdo).
    """
    if duration_seconds <= 0:
        duration_byte = 0x30
    else:
        duration_byte = min(0x30 + duration_seconds, 0xFF)

    if isinstance(content, str):
        body = encode_text(content)
    else:
        body = bytes(content)

    payload = bytes([duration_byte]) + body
    if len(payload) > MAX_PAYLOAD_SIZE:
        raise ValueError(f"Payload da QuickMessage excede {MAX_PAYLOAD_SIZE} bytes (atual: {len(payload)})")

    return payload


def build_quick_message_frame(
    dest: int,
    content: str | bytes,
    duration_seconds: int = 0,
) -> bytes:
    """Gera quadro completo para CMD 0x82 (QuickMessage)."""
    payload = format_quick_message_payload(content, duration_seconds)
    return build_frame(dest=dest, cmd=CMD_QUICK_MESSAGE, payload=payload)


def build_out_quick_message_frame(dest: int) -> bytes:
    """Gera quadro completo para CMD 0x83 (OutQuickMessage - encerrar mensagem rápida)."""
    return build_frame(dest=dest, cmd=CMD_OUT_QUICK_MESSAGE, payload=b"")
