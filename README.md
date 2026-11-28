
# Embedded Hardware Validation & Protocol Analysis Platform

An STM32 and FPGA-based platform for automated hardware validation,
signal acquisition, communication protocol analysis, and fault injection.

**Status:** Active development — host-side protocol implementation
and validation complete.

## Overview

The platform is designed to generate test signals, acquire analog and
digital measurements, verify communication integrity, and characterize
hardware performance through automated testing.

Development is divided into two stages:

- **Stage 1 — Embedded system:** STM32-based signal generation,
  data acquisition, communication, and Python-driven validation.
- **Stage 2 — FPGA integration:** Custom RTL for digital signal
  capture, protocol decoding, buffering, and verification.

## Planned System Architecture

```mermaid
flowchart TD
    A["Host PC - Python validation"] <-->|USB / UART| B["STM32F446RE"]
    B -->|Test stimulus| C["Device under test"]
    C -->|Measured response| B
    B <-->|Digital interface| D["FPGA - SystemVerilog"]
    C -->|Digital signals| D
    D -->|Capture data| A
```

## Current Implementation

- Portable C binary packet encoder
- Fixed-width, little-endian packet serialization
- CRC-8/SMBUS error detection
- Python packet decoder and validation
- Deterministic testing across 1,000 generated packets
- Single-bit corruption injection and rejection testing

The current implementation runs on a host computer independently
of the target microcontroller, allowing protocol functionality to
be verified before hardware integration.

## Communication Protocol

Each packet contains six bytes:

| Byte(s) | Field | Format |
|---------|-------|--------|
| 0 | Synchronization marker | 0xAA |
| 1–2 | Sequence number | uint16, little-endian |
| 3–4 | Sample | uint16, little-endian |
| 5 | CRC | CRC-8/SMBUS |

The sequence field enables future detection of missing packets,
while the CRC provides detection of data corruption.

CRC parameters:

- Polynomial: 0x07
- Initial value: 0x00
- Input/output reflection: disabled
- Final XOR: 0x00
- Check vector: "123456789" → 0xF4

## Build and Test

Requirements: a C compiler and Python 3.

From the repository root:

```bash
cc -Wall -Wextra firmware/protocol.c -o encoder
./encoder > packets.bin
python3 host/validate.py
```

Expected output:

```text
PASS: 1000 packets validated
PASS: corrupted packet rejected
```

## Repository Structure

```text
.
├── firmware/       # C protocol and future STM32 firmware
├── host/           # Python decoding and validation
├── rtl/            # Planned SystemVerilog implementation
├── docs/           # Technical documentation
└── README.md
```

## Development Roadmap

- [x] Binary communication protocol and host-side validation
- [ ] Streaming packet parser and synchronization recovery
- [ ] STM32 hardware bring-up and UART communication
- [ ] Timer-triggered data acquisition and buffered transmission
- [ ] Automated hardware validation and fault injection
- [ ] FPGA UART receiver, FIFO, and trigger logic
- [ ] RTL verification using cocotb
- [ ] Synthesis, timing analysis, and physical integration
- [ ] SPI/I2C support and further hardware expansion

## Technologies

**Current:** C, Python, Git, binary serialization, CRC, automated testing

**Planned:** STM32, ARM Cortex-M4, UART, ADC, DMA, SystemVerilog,
cocotb, FPGA synthesis and static timing analysis
