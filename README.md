# Embedded Data Acquisition & Validation Platform (Stage 1)

This STM32-based instrument generates test stimuli, acquires measurements on a hardware timer and streams them to a Python host over UART for automated validation.

The goal is a programmable test platform: drive a device under test, capture its response deterministically, and prove the transport either delivers every sample or reports that it did not.

Stage 2 lives in [`fpga-protocol-analyzer`](https://github.com/midulanmathi/fpga-protocol-analyzer). It implements the FPGA receiver, packet decoder and monitor for this stream. Keeping it separate lets me test the MCU side on its own and keeps each project independent of the other's toolchain.

## Architecture

```mermaid
flowchart TD
    A["Host PC (Python)"]
    B["STM32F446RE"]
    C["Device Under Test"]
    A <-->|USB / UART| B
    B -->|Test stimulus| C
    C -->|Measured response| B
    B -.->|passive tap| D["FPGA (stage 2 repo)"]
```

The desktop harness and MCU compile the same hardware-independent protocol code, so there is only one implementation of the encoder.

## Protocol and host tools

- Portable C packet encoder with fixed-width, little-endian serialization and CRC-8/SMBUS.
- Stateful Python streaming parser with persistent buffering and resynchronisation.
- 16-bit sequence tracking that separates loss, duplication, staleness and rollover.
- Automated regression suite with systematic protocol-level fault injection.

### Packet format

| Sync | Sequence | Sample | CRC |
|------|----------|--------|-----|
| 1 byte | 2 bytes | 2 bytes | 1 byte |
| `0xAA` | `uint16` LE | `uint16` LE | CRC-8/SMBUS over bytes 0–4 |

A 12-bit ADC result leaves four bits spare in the sample field. Reserving those bits for a channel identifier (bits 13–12) and flags (15–14) keeps the frame layout the same when acquisition moves to multiple channels.

## Verification

The C encoder generates 1,000 deterministic packets for cross-language validation against the Python receiver.

The pytest suite covers:

- arbitrary receive chunk boundaries and incomplete packets
- recovery after byte insertion, deletion and corruption
- all 48 single-bit fault positions of a representative packet
- sequence rollover, missing packets, duplicates and stale packets
- CRC against the SMBUS reference vector

Hardware integration is where I measure physical timing, throughput, jitter and CPU load. Independent counters are the reference for sustained-run measurements.

## Build & test

Requirements: GCC or Clang, Python 3, pytest.

For ST-LINK enumeration and flashing, use a USB data cable that matches your board revision: older NUCLEO-F446RE boards use Mini-B rather than Micro-B.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest

cc -Wall -Wextra -Ifirmware/stm32-validation/Core/Inc firmware/test_encoder.c firmware/stm32-validation/Core/Src/protocol.c -o encoder
./encoder > packets.bin
python -m host.validate
python -m pytest -v
```

## Repository structure

```text
firmware/    protocol library (shared) and stm32-validation CubeMX project
host/        Python receiver, parser and validation
tests/       automated regression tests
docs/        technical documentation and acceptance criteria
```

## Roadmap

- [ ] Bring up the STM32 and verify UART communication.
- [ ] Add timer-triggered acquisition and measure interrupt and DMA acquisition against polling.
- [ ] Add programmable test stimulus generation and exercise high-throughput UART transport in sustained runs.
