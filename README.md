# Driver Drowsiness Detection System - AI Project

## Project Overview
This project uses AI and Computer Vision to detect driver drowsiness by monitoring eye closure patterns. When drowsiness is detected, a buzzer alert is triggered to wake the driver.

## Components Required

### Hardware Components
1. **Raspberry Pi / Laptop** - For running the AI model
2. **USB Camera** - For capturing driver face
3. **Buzzer Module** - For audio alert
4. **Arduino (Optional)** - For hardware-level buzzer control
5. **Jumper Wires** - For connections

### Software Dependencies
```
opencv-python>=4.8.0
dlib>=19.24.0
numpy>=1.24.0
pygame>=2.5.0
```

## System Block Diagram

```
┌─────────────┐    ┌──────────────┐    ┌───────────────┐    ┌─────────┐
│   Camera    │───>│  Face        │───>│  Eye          │───>│  Alert  │
│   (Input)   │    │  Detection   │    │  Closure      │    │  System │
│             │    │  (dlib)      │    │  Analysis     │    │(Buzzer) │
└─────────────┘    └──────────────┘    └───────────────┘    └─────────┘
```

## How It Works

1. **Face Detection**: The camera captures video frames continuously
2. **Landmark Detection**: Using dlib's face landmark predictor to identify 68 facial points
3. **Eye Analysis**: Calculate Eye Aspect Ratio (EAR) using eye landmarks
4. **Drowsiness Detection**: If EAR falls below threshold for extended period, drowsiness is detected
5. **Alert**: Buzzer/sound alert is triggered to wake the driver

## Eye Aspect Ratio (EAR) Formula

```
        P2 - P6
EAR = -----------
        P3 - P5

Where P1-P6 are eye landmark points
```

Normal eye open: EAR ≈ 0.25-0.35
Eye closed: EAR < 0.20 (threshold)

## Installation Instructions

```bash
# Install dependencies
pip install opencv-python dlib numpy pygame

# For dlib on Windows, you may need to install cmake first
pip install cmake
pip install dlib
```

## Usage

```bash
python drowsiness_detection.py
```

## Safety Features
- Configurable drowsiness threshold
- Configurable alert duration
- Cooldown period to prevent false alarms
