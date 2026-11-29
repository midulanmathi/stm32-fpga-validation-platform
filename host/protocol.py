import struct

SYNC = b"\xaa"
PACKET_SIZE = 6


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
    if len(packet) != PACKET_SIZE or packet[:1] != SYNC:
        raise ValueError("invalid packet")

    if crc8(packet[:-1]) != packet[-1]:
        raise ValueError("crc mismatch")

    return struct.unpack("<HH", packet[1:5])
