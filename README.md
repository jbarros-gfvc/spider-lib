# spider-lib

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Biblioteca Python sem dependências externas (**stdlib pura**) para comunicação e controle de painéis eletrônicos de LED **Spider** via **RS-232**, **RS-485** e **TCP/IP**.

Desenvolvida com base estrita no manual oficial do protocolo de comunicação Spider.

---

## Recursos

- **Zero dependências externas**: usa exclusivamente recursos nativos da biblioteca padrão do Python (`ctypes`, `socket`, `termios`, `os`).
- **Compatibilidade multiplataforma**:
  - **Windows**: API nativa `kernel32` (`CreateFileW`, `SetCommState`, `ReadFile`, `WriteFile`).
  - **Linux / POSIX**: chamada de sistema `termios` e `os.open` nativos.
- **Transportes inclusos**:
  - `SerialTransport`: comunicação nativa com portas seriais (`COMx` ou `/dev/ttyUSBx`).
  - `TCPTransport`: conexão direta via sockets TCP/IP.
  - `StreamTransport`: interoperabilidade com fluxos genéricos (`io.BytesIO`, `pyserial`, etc.).
  - `MockTransport`: para simulações e testes unitários automatizados.
- **Protocolo Spider completo**:
  - Enquadramento de frames (`SOH`, `STX`, `ETX`, `BCC`).
  - Algoritmo de verificação de redundância (BCC de STX até ETX inclusive).
  - Tabela completa de conversão para caracteres acentuados nativos do painel (`ç`, `á`, `ã`, `é`, `ó`, etc.).
  - Enums para cores (monocromático e tricolor RGY), velocidades de rolagem, fontes, efeitos visuais, posições de cursor e gráficos pré-gravados.
- **Comandos de Alto Nível**:
  - **Mensagem Rápida (`QuickMessage` - CMD 0x82)** temporizada (1 a 207s) ou permanente.
  - **Cancelamento (`OutQuickMessage` - CMD 0x83)** para retorno à programação residente.
  - **Controle de Relé / Buzzer** (`set_relay(True/False)`).
- **`MessageBuilder`**: construtor fluente para compor mensagens complexas com mudança de cores, fontes, posicionamentos e efeitos.

---

## Instalação

### Direto do GitHub

```bash
# pip
pip install git+https://github.com/jbarros-gfvc/spider-lib.git

# uv
uv add git+https://github.com/jbarros-gfvc/spider-lib.git
```

### Local / Desenvolvimento

```bash
# Modo editável
pip install -e .

# Ou com uv
uv pip install -e .
```

---

## Exemplos de Uso

### 1. Comunicação Serial (RS-232 / RS-485)

Padrão Spider: **4800 bps, 8 data bits, sem paridade, 1 stop bit (8N1)**.

```python
from spider_lib import SpiderClient

# Windows: "COM1", "COM2"... | Linux: "/dev/ttyUSB0", "/dev/ttyS0"...
with SpiderClient.serial("COM1", baudrate=4800, default_dest=1) as client:
    # Envia mensagem rápida temporizada por 5 segundos
    client.send_quick_message("ATENÇÃO: VEÍCULO NA BALANÇA", duration_seconds=5)
```

### 2. Conexão TCP/IP

Para painéis com módulo ethernet ou conversores seriais IP:

```python
from spider_lib import SpiderClient

with SpiderClient.tcp("192.168.1.100", port=4001, default_dest=1) as client:
    # Mensagem permanente (duration_seconds=0)
    client.send_quick_message("PRODUÇÃO INICIADA")
```

### 3. Mensagem Formatada com Cores e Efeitos (`MessageBuilder`)

```python
from spider_lib import (
    Color,
    Cursor,
    Effect,
    Font,
    MessageBuilder,
    SpiderClient,
)

msg = (
    MessageBuilder()
    .cursor(Cursor.CENTER)
    .font(Font.DEFAULT)
    .color(Color.YELLOW)
    .text("ALERTA: ")
    .color(Color.RED_BRIGHT)
    .text("ÁREA RESTRITA")
    .effect(Effect.BLINK)
    .pause(2)
)

with SpiderClient.serial("COM1", baudrate=4800) as client:
    client.send_quick_message(msg, duration_seconds=10)
```

### 4. Controle de Relé / Bip

```python
with SpiderClient.serial("COM1", baudrate=4800) as client:
    # Aciona relé / alarme sonoro
    client.set_relay(True)

    # Desliga relé
    client.set_relay(False)
```

### 5. Cancelar Mensagem Rápida

Retorna imediatamente para o conteúdo residente gravado na memória do painel:

```python
with SpiderClient.serial("COM1") as client:
    client.cancel_quick_message()
```

---

## Documentação do MessageBuilder

O `MessageBuilder` oferece uma interface fluente (`fluent interface`) encadeável para compor mensagens dinâmicas e formatadas, tratando a conversão da tabela de acentuação do painel de forma automática.

### Métodos Disponíveis

| Método | Tipo / Parâmetro | Descrição |
|---|---|---|
| `.text(str)` | `str` | Adiciona texto codificando automaticamente os caracteres acentuados |
| `.color(Color)` | `Color.*` | Altera a cor dos caracteres subsequentes |
| `.font(Font)` | `Font.*` | Define tipo e estilo de caractere (3, 5 ou 7 colunas, normal ou dobrado) |
| `.cursor(Cursor)` | `Cursor.*` | Posicionamento (linha superior, inferior, centralizado) |
| `.speed(Speed)` | `Speed.*` | Velocidade de rolagem (SPEED_1 a SPEED_4) |
| `.effect(Effect)` | `Effect.*` | Efeito de tela e transição (rolagem, cortina, zoom, etc.) |
| `.graphic(PreRecordedGraphic)` | `PreRecordedGraphic.*` | Insere gráfico pré-gravado de fábrica (carro, chave, telefone, etc.) |
| `.pause(times=1)` | `int` | Insere pausa estática (~2s por ciclo) |
| `.blink()` | - | Insere efeito pisca (3 repetições) |
| `.clock(times=1)` | `int` | Exibe relógio (~3s por comando) |
| `.calendar(times=1)` | `int` | Exibe calendário (~3s por comando) |
| `.raw(bytes \| int)` | `bytes` / `int` | Insere byte(s) brutos no buffer |
| `.clear()` | - | Limpa o buffer interno |
| `.build()` | -> `bytes` | Retorna o payload de bytes compilado |

### Enums Disponíveis

- **`Color`**: `GREEN_DIM`, `GREEN_BRIGHT`, `GREEN_LIME`, `YELLOW`, `AMBER`, `ORANGE`, `RED_DIM`, `RED_BRIGHT`, `GRADIENT`, combinações com fundo (`RED_ON_YELLOW`, `RED_ON_GREEN`, `GREEN_ON_RED`) e sombras.
- **`Font`**: `FONT_1` (3 col), `FONT_2` (5 col), `FONT_3` (7 col) com variações `_DOUBLE_WIDTH`, `_EXPANDED` e `_EXPANDED_DOUBLE`.
- **`Cursor`**: `TOP_LINE`, `BOTTOM_LINE`, `CENTER`, `FIX_BOTTOM_EDIT_TOP`, `FIX_TOP_EDIT_BOTTOM`.
- **`Effect`**: `ROLL_UP`, `ROLL_DOWN`, `OPEN_RIGHT`, `OPEN_WINDOW`, `CLOSE_WINDOW`, `ZOOM`, `ROTATE`, `PACMAN`, `TURTLE`, `GUILLOTINE`, `LETTER_BY_LETTER`.
- **`PreRecordedGraphic`**: `PHONE`, `CAR`, `HEARTS`, `HELICOPTER`, `AIRPLANE`, `SCOOTER`, `BICYCLE`, `GLASSES`, `HOUSE`, `KEY`.

### Exemplo Prático Completo

Demonstração combinando posicionamento em duas linhas, alternância de fontes, cores, ícone pré-gravado, acentuação, relógio e efeito de pisca:

```python
from spider_lib import (
    Color,
    Cursor,
    Effect,
    Font,
    MessageBuilder,
    PreRecordedGraphic,
    SpiderClient,
)

msg = (
    MessageBuilder()
    # Linha Superior: ícone de carro + texto em amarelo
    .cursor(Cursor.TOP_LINE)
    .font(Font.FONT_2)
    .graphic(PreRecordedGraphic.CAR)
    .color(Color.YELLOW)
    .text(" BALANÇA 01")
    # Linha Inferior: peso em destaque verde forte
    .cursor(Cursor.BOTTOM_LINE)
    .font(Font.FONT_2_DOUBLE_WIDTH)
    .color(Color.GREEN_BRIGHT)
    .text("38.450 KG")
    # Efeito de pisca e pausa
    .blink()
    .pause(2)
    # Exibe hora do painel por ~3 segundos
    .clock()
)

# Envia via porta serial (COM1 ou /dev/ttyUSB0) por 15 segundos
with SpiderClient.serial("COM1", baudrate=4800) as client:
    client.send_quick_message(msg, duration_seconds=15)
```

---

## Teste Manual Rápido

Para validar a porta serial diretamente via linha de comando:

```powershell
# PowerShell (Windows) - Teste simples
$env:PYTHONPATH="src"
uv run python -c "from spider_lib import SpiderClient; c = SpiderClient.serial('COM1', 4800); c.connect(); print('ACK:', c.send_quick_message('TESTE', duration_seconds=3)); c.disconnect()"

# PowerShell (Windows) - Teste com MessageBuilder formatado
uv run python -c "from spider_lib import SpiderClient, MessageBuilder, Color, Cursor, Effect; m = MessageBuilder().cursor(Cursor.TOP_LINE).color(Color.YELLOW).text('TESTE ').color(Color.GREEN_BRIGHT).text('OK').blink(); c = SpiderClient.serial('COM1', 4800); c.connect(); print('ACK:', c.send_quick_message(m, duration_seconds=5)); c.disconnect()"
```

```bash
# Bash (Linux)
PYTHONPATH=src python3 -c "from spider_lib import SpiderClient; c = SpiderClient.serial('/dev/ttyUSB0', 4800); c.connect(); print('ACK:', c.send_quick_message('TESTE', duration_seconds=3)); c.disconnect()"
```

---

## Desenvolvimento e Testes

### Executar Testes Unitários

```bash
# Com uv
uv run pytest -p no:cacheprovider

# Com python padrão
python -m unittest discover -s tests -v
```

### Linters e Checagem de Estilo (Ruff)

```bash
uv run ruff check .
```

---

## Licença

Distribuído sob a licença MIT. Consulte `LICENSE` para mais informações.
