"""Testes unitários completos para spider-lib sem dependências externas."""

import io
import unittest

from spider_lib import (
    CMD_OUT_QUICK_MESSAGE,
    CMD_QUICK_MESSAGE,
    Color,
    Cursor,
    Effect,
    Font,
    MessageBuilder,
    MockTransport,
    PreRecordedGraphic,
    Speed,
    SpiderClient,
    SpiderNakError,
    StreamTransport,
    build_frame,
    calculate_bcc,
    encode_text,
    format_quick_message_payload,
    parse_frame,
)


class TestProtocol(unittest.TestCase):
    def test_bcc_quick_message_from_manual(self):
        # Exemplo página 26 do manual:
        # STX(02) DEST(01) CMD(82) NCHAR(11) QAPR(30) + 'Fogo no setor 4 ' + ETX(03) -> BCC=A6
        data = bytes([0x02, 0x01, 0x82, 0x11, 0x30]) + b"Fogo no setor 4 " + bytes([0x03])
        self.assertEqual(calculate_bcc(data), 0xA6)

    def test_bcc_out_quick_message_from_manual(self):
        # Exemplo página 26 do manual:
        # STX(02) DEST(01) CMD(83) NCHAR(00) ETX(03) -> BCC=4E
        data = bytes([0x02, 0x01, 0x83, 0x00, 0x03])
        self.assertEqual(calculate_bcc(data), 0x4E)

    def test_build_and_parse_frame(self):
        payload = b"TESTE 123"
        frame = build_frame(dest=1, cmd=CMD_QUICK_MESSAGE, payload=payload)
        self.assertEqual(frame[0], 0x01)  # SOH
        self.assertEqual(frame[1], 0x02)  # STX
        self.assertEqual(frame[2], 0x01)  # DEST
        self.assertEqual(frame[3], CMD_QUICK_MESSAGE)
        self.assertEqual(frame[4], len(payload))
        self.assertEqual(frame[5:5 + len(payload)], payload)
        self.assertEqual(frame[-2], 0x03)  # ETX

        dest, cmd, extracted_payload = parse_frame(frame)
        self.assertEqual(dest, 1)
        self.assertEqual(cmd, CMD_QUICK_MESSAGE)
        self.assertEqual(extracted_payload, payload)

    def test_invalid_destination(self):
        with self.assertRaises(ValueError):
            build_frame(dest=0, cmd=0x82, payload=b"")
        with self.assertRaises(ValueError):
            build_frame(dest=33, cmd=0x82, payload=b"")

    def test_oversized_payload(self):
        huge_payload = b"A" * 241
        with self.assertRaises(ValueError):
            build_frame(dest=1, cmd=0x82, payload=huge_payload)

    def test_corrupt_bcc_detection(self):
        frame = bytearray(build_frame(dest=1, cmd=CMD_QUICK_MESSAGE, payload=b"ABC"))
        frame[-1] ^= 0xFF  # Corrompe o BCC
        with self.assertRaises(ValueError):
            parse_frame(bytes(frame))

    def test_accent_encoding(self):
        text = "Atenção: Açaí, café e maçã!"
        encoded = encode_text(text)
        # ç -> 0x81, ã -> 0x90, í -> 0x93, é -> 0x91
        self.assertIn(0x81, encoded)
        self.assertIn(0x90, encoded)
        self.assertIn(0x93, encoded)
        self.assertIn(0x91, encoded)


class TestBuilder(unittest.TestCase):
    def test_builder_chaining(self):
        msg = (
            MessageBuilder()
            .cursor(Cursor.CENTER)
            .color(Color.YELLOW)
            .speed(Speed.SPEED_2)
            .font(Font.FONT_2)
            .text("AVISO")
            .blink()
            .graphic(PreRecordedGraphic.CAR)
            .build()
        )
        expected = bytes([
            int(Cursor.CENTER),
            int(Color.YELLOW),
            int(Speed.SPEED_2),
            int(Font.FONT_2),
            ord("A"), ord("V"), ord("I"), ord("S"), ord("O"),
            int(Effect.BLINK),
            int(PreRecordedGraphic.CAR),
        ])
        self.assertEqual(msg, expected)


class TestQuickMessage(unittest.TestCase):
    def test_permanent_duration(self):
        payload = format_quick_message_payload("OLA", duration_seconds=0)
        self.assertEqual(payload[0], 0x30)
        self.assertEqual(payload[1:], b"OLA")

    def test_timed_duration(self):
        payload = format_quick_message_payload("OLA", duration_seconds=10)
        self.assertEqual(payload[0], 0x30 + 10)

    def test_max_duration_clamp(self):
        payload = format_quick_message_payload("OLA", duration_seconds=300)
        self.assertEqual(payload[0], 0xFF)


class TestClientWithMock(unittest.TestCase):
    def test_client_send_quick_message_success(self):
        mock = MockTransport()
        client = SpiderClient(transport=mock, default_dest=1)
        res = client.send_quick_message("TESTE OK")
        self.assertTrue(res)
        self.assertEqual(len(mock.received_frames), 1)
        dest, cmd, payload = mock.received_frames[0]
        self.assertEqual(dest, 1)
        self.assertEqual(cmd, CMD_QUICK_MESSAGE)
        self.assertEqual(payload[0], 0x30)
        self.assertEqual(payload[1:], b"TESTE OK")

    def test_client_cancel_quick_message(self):
        mock = MockTransport()
        client = SpiderClient(transport=mock, default_dest=2)
        res = client.cancel_quick_message()
        self.assertTrue(res)
        self.assertEqual(len(mock.received_frames), 1)
        dest, cmd, payload = mock.received_frames[0]
        self.assertEqual(dest, 2)
        self.assertEqual(cmd, CMD_OUT_QUICK_MESSAGE)
        self.assertEqual(payload, b"")

    def test_client_nak_retry_and_failure(self):
        mock = MockTransport(should_fail=True)
        client = SpiderClient(transport=mock, default_dest=1)
        with self.assertRaises(SpiderNakError):
            client.send_quick_message("FALHA ESPERADA", retries=1)
        # Deveria ter tentado 2 vezes (1 + retry)
        self.assertEqual(len(mock.sent_data), 2)


class TestStreamTransport(unittest.TestCase):
    def test_stream_transport_read_write(self):
        stream = io.BytesIO()
        transport = StreamTransport(stream)
        transport.send(b"\x01\x02\x03")
        stream.seek(0)
        received = transport.receive(3)
        self.assertEqual(received, b"\x01\x02\x03")


if __name__ == "__main__":
    unittest.main()
