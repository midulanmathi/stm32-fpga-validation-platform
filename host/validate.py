
import struct
from pathlib import Path


def crc8(data):
    crc = 0

    for byte in data:
        crc ^= byte

        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x07) & 0xFF
            else:
                crc = (crc << 1) & 0xFF

    return crc


def decode_packet(packet):
    if len(packet) != 6 or packet[0] != 0xAA:
        raise ValueError("invalid packet")

    if crc8(packet[:5]) != packet[5]:
        raise ValueError("crc mismatch")

    return struct.unpack("<HH", packet[1:5])


data = Path("packets.bin").read_bytes()

assert crc8(b"123456789") == 0xF4
assert len(data) == 6000

for i in range(1000):
    packet = data[i * 6:(i + 1) * 6]

    seq, sample = decode_packet(packet)

    assert seq == i
    assert sample == i * 3

print("PASS: 1000 packets validated")

corrupted = bytearray(data[:6])
corrupted[3] ^= 0x01

try:
    decode_packet(corrupted)
except ValueError:
    print("PASS: corrupted packet rejected")
else:
    raise AssertionError("corruption undetected")

