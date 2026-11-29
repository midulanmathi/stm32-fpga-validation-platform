
from host.protocol import SYNC, PACKET_SIZE, decode_packet


class StreamParser:
    def __init__(self):
        self.buffer = bytearray()
        self.discarded_bytes = 0
        self.invalid_candidates = 0

    def feed(self, chunk):
        self.buffer.extend(chunk)
        packets = []

        while True:
            start = self.buffer.find(SYNC)

            if start == -1:
                self.discarded_bytes += len(self.buffer)
                self.buffer.clear()
                break

            if start > 0:
                self.discarded_bytes += start
                del self.buffer[:start]

            if len(self.buffer) < PACKET_SIZE:
                break

            candidate = self.buffer[:PACKET_SIZE]

            try:
                packet = decode_packet(candidate)

            except ValueError:
                self.invalid_candidates += 1
                self.discarded_bytes += 1
                del self.buffer[0]
                continue

            packets.append(packet)
            del self.buffer[:PACKET_SIZE]

        return packets

class SequenceTracker:
    def __init__(self):
        self.last = None
        self.missing = 0
        self.duplicates = 0
        self.stale = 0

    def observe(self, seq):
        if self.last is None:
            self.last = seq
            return

        delta = (seq - self.last) & 0xFFFF

        if delta == 0:
            self.duplicates += 1
            return

        if delta >= 0x8000:
            self.stale += 1
            return

        self.missing += delta - 1
        self.last = seq

