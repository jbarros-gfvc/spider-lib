"""Transporte Serial nativo (sem dependências externas) para Windows e Linux."""

import contextlib
import os
import sys
import time

from spider_lib.transport.base import (
    BaseTransport,
    SpiderCommunicationError,
    SpiderTimeoutError,
)

IS_WINDOWS = sys.platform == "win32"

if IS_WINDOWS:
    import ctypes
    from ctypes import wintypes

    GENERIC_READ = 0x80000000
    GENERIC_WRITE = 0x40000000
    OPEN_EXISTING = 3
    FILE_ATTRIBUTE_NORMAL = 0x80
    INVALID_HANDLE_VALUE = wintypes.HANDLE(-1).value

    class COMMTIMEOUTS(ctypes.Structure):
        _fields_ = [
            ("ReadIntervalTimeout", wintypes.DWORD),
            ("ReadTotalTimeoutMultiplier", wintypes.DWORD),
            ("ReadTotalTimeoutConstant", wintypes.DWORD),
            ("WriteTotalTimeoutMultiplier", wintypes.DWORD),
            ("WriteTotalTimeoutConstant", wintypes.DWORD),
        ]

    class DCB(ctypes.Structure):
        _fields_ = [
            ("DCBlength", wintypes.DWORD),
            ("BaudRate", wintypes.DWORD),
            ("flags", wintypes.DWORD),
            ("wReserved", wintypes.WORD),
            ("XonLim", wintypes.WORD),
            ("XoffLim", wintypes.WORD),
            ("ByteSize", wintypes.BYTE),
            ("Parity", wintypes.BYTE),
            ("StopBits", wintypes.BYTE),
            ("XonChar", ctypes.c_char),
            ("XoffChar", ctypes.c_char),
            ("ErrorChar", ctypes.c_char),
            ("EofChar", ctypes.c_char),
            ("EvtChar", ctypes.c_char),
            ("wReserved1", wintypes.WORD),
        ]

    kernel32 = ctypes.windll.kernel32
    kernel32.CreateFileW.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.LPVOID,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    kernel32.CreateFileW.restype = wintypes.HANDLE
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel32.CloseHandle.restype = wintypes.BOOL
    kernel32.BuildCommDCBW.argtypes = [wintypes.LPCWSTR, ctypes.POINTER(DCB)]
    kernel32.BuildCommDCBW.restype = wintypes.BOOL
    kernel32.SetCommState.argtypes = [wintypes.HANDLE, ctypes.POINTER(DCB)]
    kernel32.SetCommState.restype = wintypes.BOOL
    kernel32.SetCommTimeouts.argtypes = [wintypes.HANDLE, ctypes.POINTER(COMMTIMEOUTS)]
    kernel32.SetCommTimeouts.restype = wintypes.BOOL
    kernel32.WriteFile.argtypes = [
        wintypes.HANDLE,
        wintypes.LPCVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    ]
    kernel32.WriteFile.restype = wintypes.BOOL
    kernel32.ReadFile.argtypes = [
        wintypes.HANDLE,
        wintypes.LPVOID,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
        wintypes.LPVOID,
    ]
    kernel32.ReadFile.restype = wintypes.BOOL


class SerialTransport(BaseTransport):
    """Comunicação serial RS-232 / RS-485 em pura biblioteca padrão (stdlib).

    No Windows utiliza Windows API (kernel32).
    No Linux utiliza termios e os.open.
    """

    def __init__(self, port: str, baudrate: int = 4800, timeout: float = 3.0) -> None:
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._handle = None
        self._fd: int | None = None

    def connect(self) -> None:
        if self.is_connected():
            return

        if IS_WINDOWS:
            self._connect_windows()
        else:
            self._connect_posix()

    def _connect_windows(self) -> None:
        kernel32 = ctypes.windll.kernel32
        port_path = self.port
        if not port_path.startswith(r"\\.\\"):
            port_path = rf"\\.\{self.port}"

        handle = kernel32.CreateFileW(
            port_path,
            GENERIC_READ | GENERIC_WRITE,
            0,
            None,
            OPEN_EXISTING,
            FILE_ATTRIBUTE_NORMAL,
            None,
        )

        if handle == INVALID_HANDLE_VALUE or not handle:
            err = ctypes.GetLastError()
            raise SpiderCommunicationError(f"Não foi possível abrir porta {self.port} (WinError {err})")

        dcb = DCB()
        dcb.DCBlength = ctypes.sizeof(DCB)
        dcb_def = f"baud={self.baudrate} parity=N data=8 stop=1"
        if not kernel32.BuildCommDCBW(dcb_def, ctypes.byref(dcb)):
            kernel32.CloseHandle(handle)
            raise SpiderCommunicationError(f"Erro ao configurar DCB serial para {self.port}")

        if not kernel32.SetCommState(handle, ctypes.byref(dcb)):
            kernel32.CloseHandle(handle)
            raise SpiderCommunicationError(f"Erro ao aplicar SetCommState na porta {self.port}")

        # Configura timeouts
        ms_timeout = int(self.timeout * 1000)
        timeouts = COMMTIMEOUTS(
            ReadIntervalTimeout=50,
            ReadTotalTimeoutMultiplier=0,
            ReadTotalTimeoutConstant=ms_timeout,
            WriteTotalTimeoutMultiplier=0,
            WriteTotalTimeoutConstant=ms_timeout,
        )
        if not kernel32.SetCommTimeouts(handle, ctypes.byref(timeouts)):
            kernel32.CloseHandle(handle)
            raise SpiderCommunicationError(f"Erro ao configurar timeouts na porta {self.port}")

        self._handle = handle

    def _connect_posix(self) -> None:
        try:
            import termios
        except ImportError as e:
            raise SpiderCommunicationError(f"Plataforma POSIX sem suporte termios: {e}")

        try:
            fd = os.open(self.port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            attrs = termios.tcgetattr(fd)

            baud_attr = getattr(termios, f"B{self.baudrate}", None)
            if baud_attr is None:
                baud_attr = termios.B4800

            # 8N1
            attrs[0] = 0  # iflag
            attrs[1] = 0  # oflag
            attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL  # cflag
            attrs[3] = 0  # lflag
            attrs[4] = baud_attr  # ispeed
            attrs[5] = baud_attr  # ospeed
            attrs[6][termios.VMIN] = 0
            attrs[6][termios.VTIME] = int(self.timeout * 10)

            termios.tcsetattr(fd, termios.TCSANOW, attrs)
            self._fd = fd
        except Exception as e:
            raise SpiderCommunicationError(f"Falha ao abrir porta serial POSIX {self.port} -> {e}") from e

    def disconnect(self) -> None:
        if IS_WINDOWS and self._handle is not None:
            ctypes.windll.kernel32.CloseHandle(self._handle)
            self._handle = None
        elif not IS_WINDOWS and self._fd is not None:
            with contextlib.suppress(OSError):
                os.close(self._fd)
            self._fd = None

    def is_connected(self) -> bool:
        return (self._handle is not None) if IS_WINDOWS else (self._fd is not None)

    def send(self, data: bytes) -> None:
        if not self.is_connected():
            raise SpiderCommunicationError("Porta serial não conectada")

        if IS_WINDOWS:
            written = wintypes.DWORD(0)
            success = ctypes.windll.kernel32.WriteFile(
                self._handle,
                data,
                len(data),
                ctypes.byref(written),
                None,
            )
            if not success or written.value != len(data):
                err = ctypes.GetLastError()
                raise SpiderCommunicationError(f"Erro ao transmitir via serial (WinError {err})")
        else:
            total = 0
            while total < len(data):
                n = os.write(self._fd, data[total:])
                if n <= 0:
                    raise SpiderCommunicationError("Erro ao gravar dados na porta serial POSIX")
                total += n

    def receive(self, num_bytes: int, timeout: float | None = None) -> bytes:
        if not self.is_connected():
            raise SpiderCommunicationError("Porta serial não conectada")

        effective_timeout = timeout if timeout is not None else self.timeout
        deadline = time.time() + effective_timeout
        buf = bytearray()

        if IS_WINDOWS:
            kernel32 = ctypes.windll.kernel32
            while len(buf) < num_bytes:
                if time.time() > deadline:
                    raise SpiderTimeoutError(f"Timeout aguardando {num_bytes} bytes via serial")
                chunk = (ctypes.c_char * (num_bytes - len(buf)))()
                read_bytes = wintypes.DWORD(0)
                ok = kernel32.ReadFile(
                    self._handle,
                    chunk,
                    num_bytes - len(buf),
                    ctypes.byref(read_bytes),
                    None,
                )
                if not ok:
                    err = ctypes.GetLastError()
                    raise SpiderCommunicationError(f"Erro de leitura serial (WinError {err})")
                if read_bytes.value > 0:
                    buf.extend(chunk[:read_bytes.value])
                else:
                    time.sleep(0.01)
        else:
            while len(buf) < num_bytes:
                if time.time() > deadline:
                    raise SpiderTimeoutError(f"Timeout aguardando {num_bytes} bytes via serial")
                try:
                    chunk = os.read(self._fd, num_bytes - len(buf))
                    if chunk:
                        buf.extend(chunk)
                    else:
                        time.sleep(0.01)
                except BlockingIOError:
                    time.sleep(0.01)

        return bytes(buf)
