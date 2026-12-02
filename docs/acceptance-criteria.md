# Acceptance criteria and corrections

Derived from a technical audit of the resume-facing specs, 2026-12-01. The resume is written as if these are done; this file defines what "done" means. Track per-item status in `~/wiki/career/claim-ledger.md`.

## Bandwidth budget

10 000 samples/s × 6 bytes × 10 bits (8N1) = **600 kbit/s** required.
At 921600 baud that is **65.1% utilisation** with 321.6 kbit/s headroom.
Feasible on paper. Must be shown sustainable end to end through the ST-LINK virtual COM port and the host — the MCU UART is not the only hop.

## Channel identification

Current packet has no channel field; the receiver would have to infer channel from acquisition order, which breaks when packets are lost or the sequence wraps.

Use the spare bits in the 16-bit measurement field:

| bits | meaning |
|---|---|
| 15–14 | flags |
| 13–12 | channel ID (4 channels) |
| 11–0 | 12-bit ADC sample |

No packet growth. Requires encoder, decoder and test updates.

## CPU overhead

Do not target a fixed percentage. Measure **polling vs interrupt-driven vs DMA** acquisition at the same workload and report the comparison. That is the engineering result; the percentage is a side effect.

## Three different jitter measurements

- trigger jitter — periodicity of the timer/trigger edge
- sampling timing — sample-and-hold instant relative to the trigger
- packet arrival jitter — host-side inter-arrival distribution

Do not collapse them into one number.

## Loss accounting over a long soak

The 16-bit sequence counter wraps every 65 536 packets — 15 times over one million. Sequence tracking alone cannot prove no loss. Use independent transmit and receive counters, controlled start and end conditions, and a defined test interval.

## Backpressure and overflow policy

Ready/valid exists only on the RTL side. An incoming UART byte stream cannot be paused when the FIFO fills unless flow control is implemented. Choose an explicit overflow policy (drop-newest, drop-oldest, or stall with hardware handshake) and write a test that asserts it.

## Resource reporting

Report actual LUT / register / BRAM usage and timing slack from the Quartus fit and timing reports, not a target percentage.

## RTL scope

A UART receiver decodes characters, not six-byte packets. Implying the RTL decodes packets requires a packet decoder stage: frame sync, sequence extraction, CRC verification. Beyond that, the subsystem that makes this look like real work:

1. UART receiver — input sync, baud timing, deserialisation
2. Packet decoder — frame sync, sequence field, CRC
3. FIFO and streaming interface — buffering, ready/valid, overflow handling
4. Protocol monitor — error counters, timestamps, gap detection
