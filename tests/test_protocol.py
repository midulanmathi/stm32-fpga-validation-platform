
import struct

import pytest

from host.protocol import crc8, decode_packet
from host.stream import StreamParser, SequenceTracker


def make_packet(seq, sample):
    body = struct.pack("<BHH", 0xAA, seq, sample)
    return body + bytes([crc8(body)])


def test_crc_known_vector():
    assert crc8(b"123456789") == 0xF4


def test_known_packet():
    packet = bytes.fromhex("AA 88 13 50 C3 FB")

    assert decode_packet(packet) == (5000, 50000)


@pytest.mark.parametrize("chunk_size", [1, 2, 5, 6, 7, 64])
def test_chunk_sizes(chunk_size):
    expected = [(i, 0xAA00 + i) for i in range(8)]
    stream = b"".join(make_packet(s, v) for s, v in expected)

    parser = StreamParser()
    received = []

    for offset in range(0, len(stream), chunk_size):
        received.extend(
            parser.feed(stream[offset:offset + chunk_size])
        )

    assert received == expected
    assert parser.discarded_bytes == 0
    assert len(parser.buffer) == 0


def test_partial_packet():
    parser = StreamParser()
    packet = make_packet(10, 100)

    assert parser.feed(packet[:3]) == []
    assert len(parser.buffer) == 3

    assert parser.feed(packet[3:]) == [(10, 100)]
    assert len(parser.buffer) == 0


def test_leading_garbage():
    parser = StreamParser()
    stream = b"\x11\x22\x33" + make_packet(10, 100)

    assert parser.feed(stream) == [(10, 100)]
    assert parser.discarded_bytes == 3


@pytest.mark.parametrize("fault", ["flip", "delete", "insert"])
def test_fault_recovery(fault):
    parser = StreamParser()
    damaged = bytearray(make_packet(1, 3))

    if fault == "flip":
        damaged[3] ^= 0x01

    elif fault == "delete":
        del damaged[3]

    elif fault == "insert":
        damaged.insert(3, 0x99)

    stream = (
        make_packet(0, 0)
        + damaged
        + make_packet(2, 6)
    )

    received = parser.feed(stream)

    assert received == [(0, 0), (2, 6)]
    assert parser.invalid_candidates >= 1

    tracker = SequenceTracker()

    for seq, sample in received:
        tracker.observe(seq)

    assert tracker.missing == 1


def test_single_bit_errors():
    original = make_packet(123, 456)

    for bit in range(48):
        damaged = bytearray(original)

        byte_index = bit // 8
        bit_index = bit % 8

        damaged[byte_index] ^= 1 << bit_index

        with pytest.raises(ValueError):
            decode_packet(damaged)


def test_sequence_tracking():
    tracker = SequenceTracker()

    for seq in [65534, 65535, 0, 2, 2, 1, 3]:
        tracker.observe(seq)

    assert tracker.missing == 1
    assert tracker.duplicates == 1
    assert tracker.stale == 1
    assert tracker.last == 3

