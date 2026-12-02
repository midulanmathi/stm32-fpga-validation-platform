
# Embedded Hardware Validation & Protocol Analysis Platform

An STM32 and FPGA-based test platform for automated signal generation, data acquisition, communication protocol analysis, and fault injection.

The goal is to develop a programmable instrument that stimulates a device under test (DUT), captures its response, detects faults, and characterizes hardware performance.

**Status:** In development — host-side protocol implementation and validation. Next: STM32 hardware integration.

## System Architecture

```mermaid
flowchart TD
    A["Host PC — Python"]
    B["STM32F446RE"]
    C["Device Under Test"]
    D["FPGA — SystemVerilog"]

    A <-->|USB / UART| B
    B -->|Test stimulus| C
    C -->|Measured response| B
    B <-->|Digital interface| D
    C -->|Digital signals| D
    D -->|Capture data| A
```

- **Stage 1 — STM32:** Hardware-timed signal generation and data acquisition using timers, ADC, DMA, and interrupts, with Python-driven automated validation.
- **Stage 2 — FPGA:** Custom SystemVerilog RTL for digital signal capture, protocol decoding, buffering, and trigger logic, verified using cocotb.

Hardware-independent protocol logic is developed and tested separately from target-specific firmware to simplify validation and integration.

## Current Implementation

- Portable C packet encoder with fixed-width, little-endian binary serialization and CRC-8/SMBUS error detection.
- Stateful Python streaming parser with persistent buffering and synchronization recovery.
- Modular 16-bit sequence tracking for packet loss, duplication, stale packets, and counter rollover.
- Automated regression testing and systematic protocol-level fault injection.

### Packet Format

| Sync | Sequence | Sample | CRC |
|------|----------|--------|-----|
| 1 byte | 2 bytes | 2 bytes | 1 byte |
| `0xAA` | `uint16` | `uint16` | CRC-8/SMBUS |

The fixed six-byte format minimizes communication overhead and simplifies parsing in both firmware and RTL.

## Verification

The C encoder generates 1,000 deterministic packets for cross-language validation against the Python receiver.

The pytest regression suite covers:

- Arbitrary receive chunk boundaries and incomplete packets
- Synchronization recovery following byte insertion, deletion, and corruption
- Single-bit fault injection across all 48 bit positions of a representative packet
- Sequence rollover, missing packets, duplicates, and stale packets
- CRC verification against a standard reference vector

Physical timing, throughput, sampling jitter, and CPU utilization will be characterized during hardware integration.

## Build & Test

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

## Repository Structure

```text
firmware/    C protocol implementation and embedded firmware
host/        Python receiver, parser, and validation
tests/       Automated regression tests
rtl/         FPGA implementation (planned)
docs/        Technical documentation
```

## Roadmap

- [x] Binary protocol and host-side validation
- [x] Streaming parser and sequence tracking
- [x] Regression testing and protocol fault injection
- [ ] STM32 bring-up and UART communication
- [ ] Timer-triggered acquisition and DMA buffering
- [ ] Programmable test stimulus generation
- [ ] Hardware validation and performance characterization
- [ ] FPGA UART receiver, FIFO, and trigger logic
- [ ] cocotb verification, synthesis, and timing analysis
- [ ] Physical integration and SPI/I2C expansion

