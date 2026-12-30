# GRAVITY BREAKER 🚀

### Motion-Controlled Spaceship Game

GRAVITY BREAKER is an interactive spaceship game controlled using hand movements detected by an Arduino-based motion controller.

## Features

- Motion-based spaceship navigation.
- MPU6050 accelerometer and gyroscope sensor integration.
- Python and Pygame game interface.
- Falling asteroid obstacles.
- Collision detection and health system.
- Temporary shield with cooldown.
- Live sensor readings.

## Hardware

- Arduino Nano
- MPU6050 motion sensor
- USB power supply
- Jumper wires

## Software and Technologies

- Python
- Pygame
- PySerial
- Arduino IDE
- Embedded C/C++

## How to Run

1. Connect the Arduino and MPU6050.
2. Upload the Arduino controller program.
3. Install dependencies:

   `pip install pygame-ce pyserial`

4. Update the serial port in `main.py` to match your Arduino.
5. Run:

   `python main.py`

## Future Improvements

- Wireless wrist-mounted controller.
- Bluetooth communication.
- Improved gesture recognition.
- Additional game levels and obstacles.
- Enhanced wearable controller design.

## Project Status

Prototype under development.
