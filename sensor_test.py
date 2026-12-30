
import serial
import time

arduino = serial.Serial('COM22', 115200, timeout=1)

time.sleep(2)

print("GRAVITY BREAKER - SENSOR CONNECTED")

while True:
    try:
        data = arduino.readline().decode('utf-8').strip()

        if data:
            values = data.split(',')

            if len(values) == 2:
                roll = float(values[0])
                pitch = float(values[1])

                print(f"Roll: {roll:7.2f} | Pitch: {pitch:7.2f}")

    except KeyboardInterrupt:
        print("\nProgram stopped.")
        arduino.close()
        break

    except ValueError:
        pass
