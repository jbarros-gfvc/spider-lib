"""Construtor fluente de mensagens formatadas para painel Spider."""


from spider_lib.protocol import (
    Color,
    Cursor,
    Effect,
    Font,
    PreRecordedGraphic,
    Speed,
    encode_text,
)


class MessageBuilder:
    """Builder de blocos de caracteres formatados."""

    def __init__(self) -> None:
        self._buffer = bytearray()

    def text(self, s: str) -> "MessageBuilder":
        """Adiciona texto codificando caracteres acentuados Spider."""
        self._buffer.extend(encode_text(s))
        return self

    def color(self, color: Color) -> "MessageBuilder":
        """Define cor / padrão cromático para caracteres subsequentes."""
        self._buffer.append(int(color))
        return self

    def speed(self, speed: Speed) -> "MessageBuilder":
        """Define velocidade de rolagem."""
        self._buffer.append(int(speed))
        return self

    def cursor(self, cursor: Cursor) -> "MessageBuilder":
        """Define posição do cursor / linha de edição."""
        self._buffer.append(int(cursor))
        return self

    def font(self, font: Font) -> "MessageBuilder":
        """Define tipo e estilo de caractere."""
        self._buffer.append(int(font))
        return self

    def effect(self, effect: Effect) -> "MessageBuilder":
        """Insere comando de efeito especial / função de tela."""
        self._buffer.append(int(effect))
        return self

    def graphic(self, graphic: PreRecordedGraphic | int) -> "MessageBuilder":
        """Insere comando de gráfico pré-gravado ou customizado."""
        self._buffer.append(int(graphic))
        return self

    def pause(self, times: int = 1) -> "MessageBuilder":
        """Insere pausa (~2s por repetição)."""
        for _ in range(times):
            self._buffer.append(int(Effect.PAUSE))
        return self

    def blink(self) -> "MessageBuilder":
        """Insere efeito pisca (3x)."""
        self._buffer.append(int(Effect.BLINK))
        return self

    def clock(self, times: int = 1) -> "MessageBuilder":
        """Insere exibição de relógio (~3s por comando)."""
        for _ in range(times):
            self._buffer.append(int(Effect.CLOCK))
        return self

    def calendar(self, times: int = 1) -> "MessageBuilder":
        """Insere exibição de calendário (~3s por comando)."""
        for _ in range(times):
            self._buffer.append(int(Effect.CALENDAR))
        return self

    def raw(self, data: bytes | bytearray | int) -> "MessageBuilder":
        """Insere byte(s) brutos."""
        if isinstance(data, int):
            self._buffer.append(data)
        else:
            self._buffer.extend(data)
        return self

    def clear(self) -> "MessageBuilder":
        """Limpa o buffer atual."""
        self._buffer.clear()
        return self

    def build(self) -> bytes:
        """Retorna os bytes compilados do bloco."""
        return bytes(self._buffer)

    def __len__(self) -> int:
        return len(self._buffer)
