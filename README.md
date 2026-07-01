# Linear Audio Array

A real-time sound localization system built around an STM32H7 and an
eight-channel MEMS microphone array.

## Why?

Radar systems have always fascinated me, especially how they infer position and direction from wave propagation and time delays.

This project explores similar principles in the acoustic domain, using a microphone array to estimate direction of arrival (DOA) through signal processing and time-difference-of-arrival (TDOA) techniques.

The goal was to build a practical real-time system from scratch.

## How?

The firmware continuously samples four digital microphones using DFSDM and DMA,
streams synchronized 32-bit audio data over USB, and provides Python tools for
recording multi-channel WAV files and estimating the direction of arrival (DOA)
using cross-correlation.

## Key Files

The code below is written by me and not auto-generated.

- `linear_audio_array_python/array.py` or `realtime_data.py`
- `Core/Src/main.c`

See `demo.mp4` for some royalty-free Chopin.

## Features

- Real-time acquisition from four MEMS microphones.
- DMA double-buffering
- FreeRTOS task-based firmware
- USB CDC audio streaming
- Binary packet protocol with synchronization and sequence numbers
- Packet loss detection
- Multi-channel WAV recording
- Real-time polar direction visualization
- Delay estimation using cross-correlation
- Angle estimation using Time Difference of Arrival (TDOA)

## Architecture

MEMS microphones
        │
        ▼
 STM32
 DFSDM + DMA
        │
        ▼
 Ring buffer
        │
        ▼
 USB CDC
        │
        ▼
 Python
 ├── WAV recorder
 └── Real-time direction estimator

## Technologies

- C
- FreeRTOS
- DMA
- DFSDM
- USB CDC
- Python
- NumPy
- SciPy
- Matplotlib

## How it works

1. Four digital MEMS microphones are sampled simultaneously using the STM32 DFSDM peripheral.
2. DMA continuously fills double buffers without blocking the CPU.
3. Audio samples are copied into a ring buffer and packed into frames.
4. Packets are streamed to a host computer over USB CDC.
5. Python receives the binary stream and can either:
   - Record synchronized 32-bit multi-channel WAV files.
   - Estimate the sound source direction using cross-correlation and Time Difference of Arrival (TDOA).
6. The estimated direction is displayed in real time on a polar plot.

## License

GPLv3
