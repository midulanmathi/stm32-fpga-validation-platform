
# Embedded Hardware Validation & Protocol Analysis Platform

A modular hardware validation platform built around STM32 and FPGA architectures for automated signal generation, data acquisition, protocol analysis, and fault injection.

The objective is to develop a programmable test instrument capable of stimulating a device under test (DUT), capturing its response, detecting communication faults, and quantitatively characterizing its performance.

**Status:** In development — host-side protocol implementation, streaming parser, and regression test suite implemented. STM32 hardware integration is next.

## System Architecture

```mermaid
flowchart TD
    A["Host PC<br/>Python · Automated Testing"]
    B["STM32F446RE<br/>Embedded C · ADC · DMA · Timers"]
    C["Device Under Test"]
    D["FPGA<br/>SystemVerilog · Protocol Analysis"]

    A <-->|USB / UART| B
    B -->|Test stimulus| C
    C -->|Measured response| B
    B <-->|Digital interface| D
    C -->|Digital signals| D
    D -->|Capture data| A
```

The platform is being developed in two stages:

**Stage 1 — Embedded Hardware Validation**

- Programmable analog and digital signal generation
- Hardware-timed data acquisition using ADC, timers, interrupts, and DMA
- Binary communication protocol with error detection and synchronization recovery
- Python-based test automation, fault injection, and performance characterization
- Hardware bring-up and debugging using laboratory instrumentation

**Stage 2 — FPGA-Based Protocol Analysis**

- Custom SystemVerilog UART receiver, FIFO, and trigger logic
- Digital signal acquisition and protocol decoding
- Automated RTL verification using cocotb
- Synthesis, timing analysis, and resource utilization
- Integration with the STM32 validation platform

The architecture deliberately separates hardware-independent protocol logic from hardware-specific firmware, allowing communication and validation functionality to be tested independently before deployment.

## Current Implementation

### Binary Communication Protocol

Implemented a portable C packet encoder and Python decoder using fixed-width binary serialization and explicit little-endian byte ordering.

Each packet consists of six bytes:

| Byte | Field | Description |
|------|-------|-------------|
| 0 | Sync | 0xAA synchronization marker |
| 1–2 | Sequence | Unsigned 16-bit sequence number |
| 3–4 | Sample | Unsigned 16-bit measurement |
| 5 | CRC | CRC-8/SMBUS |

The fixed-size binary format provides predictable parsing and low communication overhead, making it suitable for resource-constrained microcontrollers and future RTL implementation.

The sequence field enables detection of missing, duplicate, and stale packets, while the CRC provides error detection.

**CRC configuration:**

| Parameter | Value |
|-----------|-------|
| Polynomial | 0x07 (x⁸ + x² + x + 1) |
| Initial value | 0x00 |
| Input/output reflection | Disabled |
| Final XOR | 0x00 |
| Standard check vector | "123456789" → 0xF4 |

### Streaming Packet Parser

Implemented a stateful receive parser that operates independently of the underlying transport interface.

The parser supports:

- Arbitrary receive chunk boundaries
- Persistent buffering of incomplete packets
- CRC-based packet validation
- Synchronization recovery following corrupted, inserted, or deleted bytes
- Diagnostic counters for discarded bytes and invalid packet candidates

A separate sequence tracker uses modular 16-bit arithmetic to identify packet loss, duplicates, and stale packets while correctly handling sequence counter rollover.

Separating packet decoding, stream framing, and sequence tracking allows each subsystem to be independently tested and reused during hardware integration.

## Verification & Testing

The validation framework combines cross-language integration testing with automated Python regression tests.

The C encoder generates 1,000 deterministic binary packets, which are processed by the Python receiver using non-aligned receive chunks. Decoded values, ordering, packet integrity, and diagnostic counters are checked against expected results.

The pytest regression suite covers the following scenarios:

| Test scenario | Expected behaviour |
|---------------|-------------------|
| Standard CRC check vector | Matches known reference value |
| Known binary packet | Correct deserialization |
| Receive chunk sizes of 1–64 bytes | Correct packet reconstruction |
| Partial packets | Buffered until complete |
| Extraneous bytes | Discarded without losing valid packets |
| Sync marker within payload | Valid packet retained |
| Single-bit corruption | Invalid packet rejected |
| Byte insertion and deletion | Packet synchronization recovered |
| Sequence rollover | No false packet loss |
| Missing and duplicate packets | Correct diagnostic counts |
| Stale sequence numbers | Sequence baseline preserved |

Systematic fault injection exercises all 48 individual bit positions of a representative packet to verify rejection of single-bit corruption.

The current tests validate protocol functionality at the host-software level. Physical signal integrity, sampling jitter, communication throughput, and hardware fault recovery will be characterized during STM32 integration.

## Build & Test

### Requirements

- C compiler (GCC or Clang)
- Python 3
- pytest

From the repository root, configure the Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install pytest
```

### Cross-Language Integration Test

Compile the C encoder, generate binary test data, and run the Python validation program:

```bash
cc -Wall -Wextra firmware/protocol.c -o encoder
./encoder > packets.bin
python -m host.validate
```

Expected output:

```text
PASS: 1000 packets validated
Missing packets: 0
Invalid candidates: 0
Discarded bytes: 0
```

### Automated Regression Tests

```bash
python -m pytest -v
```

The regression suite can be run independently of physical hardware.

## Repository Structure

```text
.
├── firmware/
│   └── protocol.c       # Portable C packet encoder
├── host/
│   ├── __init__.py
│   ├── protocol.py      # CRC and packet deserialization
│   ├── stream.py        # Streaming parser and sequence tracking
│   └── validate.py      # C-to-Python integration test
├── tests/
│   └── test_protocol.py # Automated regression tests
├── rtl/                 # Planned FPGA implementation
├── docs/                # Technical documentation
└── README.md
```

## Development Roadmap

### Stage 1 — STM32

- [x] Binary protocol specification and C implementation
- [x] Python decoding and cross-language validation
- [x] Streaming parser and synchronization recovery
- [x] Sequence tracking and rollover handling
- [x] Automated regression testing and protocol-level fault injection
- [ ] STM32 hardware bring-up and physical UART communication
- [ ] Hardware-timed ADC acquisition and DMA buffering
- [ ] Configurable analog and digital test stimulus generation
- [ ] Automated hardware testing and controlled fault injection
- [ ] Quantitative performance characterization

### Stage 2 — FPGA

- [ ] SystemVerilog UART receiver and FIFO
- [ ] Configurable digital acquisition and trigger logic
- [ ] cocotb verification and corner-case testing
- [ ] FPGA synthesis and static timing analysis
- [ ] Physical STM32–FPGA integration
- [ ] SPI and I2C protocol analysis

## Performance Characterization

Following hardware integration, the platform will be evaluated against the following metrics:

- Sustained acquisition frequency and communication throughput
- Sampling jitter and timing accuracy
- Packet loss and data integrity
- Fault detection and synchronization recovery
- CPU utilization across polling, interrupt-driven, and DMA-based implementations
- FPGA latency, resource utilization, and timing performance

Measured results, experimental procedures, and waveform captures will be documented as development progresses.

## Technologies

| Implemented | Target Hardware & Technologies |
|-------------|-------------------------------|
| C | STM32 NUCLEO-F446RE |
| Python | ARM Cortex-M4 |
| pytest | STM32CubeIDE / ST-Link |
| Binary serialization | UART / SPI / I2C |
| CRC error detection | ADC / DAC / DMA |
| Automated verification | SystemVerilog / FPGA |
| Git | cocotb / Verilator / GTKWave |

