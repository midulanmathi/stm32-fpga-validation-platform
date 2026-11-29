
from pathlib import Path

from host.protocol import crc8
from host.stream import StreamParser, SequenceTracker


def main():
    data = Path("packets.bin").read_bytes()

    assert crc8(b"123456789") == 0xF4
    assert len(data) == 6000

    parser = StreamParser()
    tracker = SequenceTracker()
    received = []

    for offset in range(0, len(data), 17):
        chunk = data[offset:offset + 17]

        for seq, sample in parser.feed(chunk):
            tracker.observe(seq)
            received.append((seq, sample))

    expected = [(i, i * 3) for i in range(1000)]

    assert received == expected
    assert tracker.missing == 0
    assert tracker.duplicates == 0
    assert tracker.stale == 0
    assert parser.invalid_candidates == 0
    assert parser.discarded_bytes == 0
    assert len(parser.buffer) == 0

    print(f"PASS: {len(received)} packets validated")
    print(f"Missing packets: {tracker.missing}")
    print(f"Invalid candidates: {parser.invalid_candidates}")
    print(f"Discarded bytes: {parser.discarded_bytes}")


if __name__ == "__main__":
    main()

