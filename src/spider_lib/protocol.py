"""Constantes e definições do protocolo do Painel Eletrônico Spider."""

from enum import IntEnum
from typing import Final

# Caracteres de controle de transmissão
SOH: Final[int] = 0x01
STX: Final[int] = 0x02
ETX: Final[int] = 0x03
ACK: Final[int] = 0x06
NAK: Final[int] = 0x15

# Comandos de comunicação (CMD)
CMD_START_SENDING: Final[int] = 0x02      # Inicia transmissão de arquivo
CMD_STOP_SENDING: Final[int] = 0x04       # Finaliza transmissão de arquivo
CMD_SEND_CHAR: Final[int] = 0x80          # Bloco do arquivo de comunicação
CMD_QUICK_MESSAGE: Final[int] = 0x82      # Mensagem rápida
CMD_OUT_QUICK_MESSAGE: Final[int] = 0x83  # Cancela mensagem rápida

MAX_PAYLOAD_SIZE: Final[int] = 240
MAX_DESTINATION: Final[int] = 0x20        # 1 a 32 (0x01 a 0x20)


class Speed(IntEnum):
    """Velocidades de rolagem de texto."""
    SPEED_1 = 0xC1
    SPEED_2 = 0xC2
    SPEED_3 = 0xC3
    SPEED_4 = 0xC4


class Cursor(IntEnum):
    """Posicionamento do cursor e controle de linhas."""
    TOP_LINE = 0xC5              # Edição na linha superior
    BOTTOM_LINE = 0xC6           # Edição na linha inferior
    CENTER = 0xC7                # Edição centralizada
    FIX_BOTTOM_EDIT_TOP = 0xC8   # Fixa linha inferior e edita superior
    FIX_TOP_EDIT_BOTTOM = 0xC9   # Fixa linha superior e edita inferior


class Effect(IntEnum):
    """Efeitos especiais e funções de tela."""
    CLOCK = 0x9A                 # Relógio (~3 seg)
    CALENDAR = 0x9B              # Calendário (~3 seg)
    PAUSE = 0x9C                 # Pausa (~2 seg)
    BLINK = 0x9D                 # Pisca (3x)
    OVERLAY = 0x9E               # Superposição
    ROLL_UP = 0x9F               # Roda para cima
    ROLL_DOWN = 0xA0             # Roda para baixo
    OPEN_RIGHT = 0xA1            # Abre à direita
    BEEP_RELAY_ON = 0xA2         # Beep / Ativa relé
    LINES = 0xA3                 # Linhas
    POINTS = 0xA4                # Pontos
    OPEN_WINDOW = 0xA5           # Abre janela
    CLOSE_WINDOW = 0xA6          # Fecha tela
    PACMAN = 0xA7                # Packman
    TURTLE = 0xA8                # Tartaruga
    GUILLOTINE = 0xA9            # Guilhotina
    ROTATE = 0xAA                # Rotação (2 voltas no eixo vertical)
    LETTER_BY_LETTER = 0xAB      # Letra a letra
    ZOOM = 0xAC                  # Amplia / reduz
    TEMPERATURE = 0xAD           # Temperatura (sensor opcional)
    COUNTDOWN = 0xAE             # Contagem regressiva
    RELAY_OFF = 0x83             # Desativa relé


class Font(IntEnum):
    """Tipos e tamanhos de caracteres."""
    FONT_1 = 0x00                        # 3 colunas básico
    FONT_1_DOUBLE_WIDTH = 0x01           # 3 colunas dobrado
    FONT_1_EXPANDED = 0x02               # 3 colunas altura dupla
    FONT_1_EXPANDED_DOUBLE = 0x03        # 3 colunas tela cheia
    FONT_2 = 0x04                        # 5 colunas básico
    FONT_2_DOUBLE_WIDTH = 0x05           # 5 colunas dobrado
    FONT_2_EXPANDED = 0x06               # 5 colunas altura dupla
    FONT_2_EXPANDED_DOUBLE = 0x07        # 5 colunas tela cheia
    FONT_3 = 0x08                        # 7 colunas básico
    FONT_3_DOUBLE_WIDTH = 0x09           # 7 colunas dobrado
    FONT_3_EXPANDED = 0x0A               # 7 colunas altura dupla
    FONT_3_EXPANDED_DOUBLE = 0x0B        # 7 colunas tela cheia


class Color(IntEnum):
    """Cores dos caracteres, fundos e sombras (padrão RGY)."""
    GREEN_DIM = 0xAF                     # Verde fraco
    GREEN_BRIGHT = 0xB0                  # Verde forte
    GREEN_LIME = 0xB1                    # Verde limão
    YELLOW = 0xB2                        # Amarelo
    AMBER = 0xB3                         # Âmbar
    ORANGE = 0xB4                        # Laranja
    RED_DIM = 0xB5                       # Vermelho fraco
    RED_BRIGHT = 0xB6                    # Vermelho forte
    GRADIENT = 0xB7                      # Degradê
    RED_ON_YELLOW = 0xB8                 # Caracter vermelho / fundo amarelo
    RED_ON_GREEN = 0xB9                  # Caracter vermelho / fundo verde
    GREEN_ON_RED = 0xBA                  # Caracter verde / fundo vermelho
    RED_ON_GREEN_SHADOW_BLACK = 0xBB     # Caracter verm. / fundo verde / sombra preta
    GREEN_ON_RED_SHADOW_BLACK = 0xBC     # Caracter verde / fundo verm. / sombra preta
    RED_ON_AMBER_SHADOW_BLACK = 0xBD     # Caracter verm. / fundo âmbar / sombra preta
    RED_SHADOW_YELLOW = 0xBE             # Caracter verm. / sombra amarela
    GREEN_SHADOW_ORANGE = 0xBF           # Caracter verde / sombra laranja
    YELLOW_SHADOW_GREEN = 0xC0           # Caracter amarelo / sombra verde


class PreRecordedGraphic(IntEnum):
    """Gráficos pré-gravados em fábrica."""
    PHONE = 0xCA                         # Telefone
    HEARTS = 0xCB                        # Corações
    HELICOPTER = 0xCC                    # Helicóptero
    AIRPLANE = 0xCD                      # Avião
    SCOOTER = 0xCE                       # Lambreta
    BICYCLE = 0xCF                       # Bicicleta
    CAR = 0xD0                           # Carro
    GLASSES = 0xD1                       # Óculos
    HOUSE = 0xD2                         # Casa
    KEY = 0xD3                           # Chave


ACCENT_MAP: dict[str, int] = {
    "Ç": 0x80, "ç": 0x81,
    "À": 0x82, "Á": 0x83, "Â": 0x84, "Ã": 0x85,
    "É": 0x86, "Ê": 0x87,
    "Í": 0x88,
    "Ó": 0x89, "Ô": 0x8A, "Õ": 0x8B,
    "Ú": 0x8C,
    "à": 0x8D, "á": 0x8E, "â": 0x8F, "ã": 0x90,
    "é": 0x91, "ê": 0x92,
    "í": 0x93,
    "ó": 0x94, "ô": 0x95, "õ": 0x96,
    "ú": 0x97,
    "Ñ": 0x98, "ñ": 0x99,
}


def encode_text(text: str) -> bytes:
    """Codifica string convertendo acentuação para tabela Spider."""
    out = bytearray()
    for char in text:
        if char in ACCENT_MAP:
            out.append(ACCENT_MAP[char])
        else:
            try:
                b = char.encode("ascii")
                out.extend(b)
            except UnicodeEncodeError:
                # Caracter sem mapeamento direto vira '?'
                out.append(0x3F)
    return bytes(out)


def calculate_bcc(data: bytes) -> int:
    """Calcula BCC de STX até ETX inclusive.

    BCC inicial = 0.
    Para cada byte: BCC = ((BCC ^ byte) << 1) & 0xFF.
    """
    bcc = 0
    for b in data:
        bcc = ((bcc ^ b) << 1) & 0xFF
    return bcc


def build_frame(dest: int, cmd: int, payload: bytes = b"") -> bytes:
    """Monta quadro de comunicação completo do protocolo Spider.

    Estrutura: SOH + STX + DEST + CMD + NCHAR + Bloco + ETX + BCC
    """
    if not (0x01 <= dest <= MAX_DESTINATION):
        raise ValueError(f"Endereço de destino inválido: {dest} (deve ser 1 a 32)")
    if len(payload) > MAX_PAYLOAD_SIZE:
        raise ValueError(f"Tamanho do payload ({len(payload)}) excede máximo ({MAX_PAYLOAD_SIZE})")

    nchar = len(payload)
    bcc_target = bytes([STX, dest, cmd, nchar]) + payload + bytes([ETX])
    bcc = calculate_bcc(bcc_target)
    return bytes([SOH]) + bcc_target + bytes([bcc])


def parse_frame(frame: bytes) -> tuple[int, int, bytes]:
    """Valida e extrai (dest, cmd, payload) de um quadro Spider recebido."""
    if len(frame) < 7:
        raise ValueError("Quadro incompleto")
    if frame[0] != SOH or frame[1] != STX:
        raise ValueError("Cabeçalho inválido: esperava SOH e STX")
    if frame[-2] != ETX:
        raise ValueError("Fim de quadro inválido: esperava ETX")

    dest = frame[2]
    cmd = frame[3]
    nchar = frame[4]
    payload = frame[5:5 + nchar]

    if len(payload) != nchar:
        raise ValueError(f"Tamanho do payload não confere: esperado {nchar}, obtido {len(payload)}")

    expected_bcc = frame[-1]
    calculated_bcc = calculate_bcc(frame[1:-1])
    if expected_bcc != calculated_bcc:
        raise ValueError(f"BCC incorreto: recebido {hex(expected_bcc)}, esperado {hex(calculated_bcc)}")

    return dest, cmd, payload
