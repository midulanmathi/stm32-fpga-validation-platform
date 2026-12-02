# Embedded Data Acquisition & Validation Platform (Stage 1)

STM32-based instrument that generates test stimuli, acquires measurements on a hardware timer, and streams them to a Python host over UART for automated validation.

The goal is a programmable test platform: drive a device under test, capture its response deterministically, and prove the transport either delivers every sample or reports that it did not.

**Status:** in development. Host-side protocol and validation are done and tested; STM32 hardware integration is next and is currently blocked on ST-LINK USB enumeration (see *Hardware blocker*).

**Stage 2 lives in a separate repository:** [`fpga-protocol-analyzer`](https://github.com/midulanmathi/fpga-protocol-analyzer) implements the FPGA receiver, packet decoder and monitor for the stream this device produces. Keeping it separate means the MCU side stays independently testable and neither project has to wait on the other's toolchain.

## Architecture

```mermaid
flowchart TD
    A["Host PC — Python"]
    B["STM32F446RE"]
    C["Device Under Test"]
    A <-->|USB / UART| B
    B -->|Test stimulus| C
    C -->|Measured response| B
    B -.->|passive tap| D["FPGA (stage 2 repo)"]
```

Hardware-independent protocol logic is compiled for both the desktop harness and the MCU, so the encoder has exactly one implementation.

## Current Implementation

- Portable C packet encoder with fixed-width, little-endian serialization and CRC-8/SMBUS.
- Stateful Python streaming parser with persistent buffering and resynchronisation.
- 16-bit sequence tracking that separates loss, duplication, staleness and rollover.
- Automated regression suite with systematic protocol-level fault injection.

### Packet format

| Sync | Sequence | Sample | CRC |
|------|----------|--------|-----|
| 1 byte | 2 bytes | 2 bytes | 1 byte |
| `0xAA` | `uint16` LE | `uint16` LE | CRC-8/SMBUS over bytes 0–4 |

A 12-bit ADC result leaves four bits spare in the sample field. Those are reserved for a channel identifier (bits 13–12) and flags (15–14) once multi-channel acquisition lands, so framing does not change when it does.

## Verification

The C encoder generates 1,000 deterministic packets for cross-language validation against the Python receiver.

The pytest suite covers:

- arbitrary receive chunk boundaries and incomplete packets
- recovery after byte insertion, deletion and corruption
- all 48 single-bit fault positions of a representative packet
- sequence rollover, missing packets, duplicates and stale packets
- CRC against the SMBUS reference vector

Physical timing, throughput, jitter and CPU load are characterised during hardware integration, not asserted ahead of it.

## Build & test

Requirements: GCC or Clang, Python 3, pytest.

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

## Hardware blocker

The Nucleo does not enumerate as a USB device, so nothing has been flashed yet. ST-LINK Server and the toolchain are installed and fine; a charge-only cable is the leading hypothesis. Board revision and connector type need checking before buying a replacement (older NUCLEO-F446RE boards use Mini-B).

## Roadmap

- [x] Binary protocol and host-side validation
- [x] Streaming parser and sequence tracking
- [x] Regression testing and protocol fault injection
- [ ] STM32 bring-up and UART communication
- [ ] Timer-triggered acquisition
- [ ] Interrupt and DMA acquisition, measured against polling
- [ ] High-throughput UART transport
- [ ] Programmable test stimulus generation
- [ ] Sustained-run characterisation with independent counters
