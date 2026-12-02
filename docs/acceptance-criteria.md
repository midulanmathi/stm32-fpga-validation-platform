# Acceptance criteria — stage 1

Provisional targets, not results. When something is measured, replace the target with the measurement and say how it was measured.

The FPGA-side criteria live in the stage 2 repository (`fpga-protocol-analyzer`).

## Bandwidth budget

10 000 samples/s × 6 bytes × 10 bit periods (8N1) = **600 kbit/s** required.
At 921600 baud that is **65.1% utilisation** with 321.6 kbit/s of headroom.

Feasible on paper. It still has to be shown sustainable end to end, and the MCU UART is not the only hop: the ST-LINK virtual COM port and the host have to keep up too. Measure the sustained rate where it actually matters.

## Channel identification

The packet currently has no channel field, so the receiver would have to infer channel from acquisition order — which breaks when packets are lost or the sequence wraps.

When multi-channel lands, use the spare bits in the 16-bit sample field:

| bits | meaning |
|---|---|
| 15–14 | flags |
| 13–12 | channel ID (4 channels) |
| 11–0 | 12-bit ADC sample |

No packet growth. Requires encoder, decoder and test updates in step.

## CPU overhead

Do not chase a fixed percentage. Measure **polling vs interrupt-driven vs DMA** acquisition at the same workload and report the comparison. The percentage is a side effect of the comparison, not the goal.

## Three separate timing measurements

- trigger jitter — periodicity of the timer trigger edge
- sampling timing — sample-and-hold instant relative to the trigger
- packet arrival jitter — host-side inter-arrival distribution

Do not collapse them into one number. A scope on the trigger pin measures the first only.

## Loss accounting

The 16-bit sequence counter wraps every 65 536 packets — 15 times over one million. Sequence tracking alone cannot prove that nothing was lost. Use independent transmit and receive counters, controlled start and end conditions, and a defined test interval.

## Deployment claims

"Use DMA" names a mechanism, not a result. Do not claim hardware double-buffer mode unless the DMA controller's double-buffer feature is actually used; a circular buffer with half-transfer callbacks is a different implementation.
