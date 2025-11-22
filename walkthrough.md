# Robot Control System Update Walkthrough

I have successfully implemented the full Arduino controller and updated the Python client to support advanced features.

## 1. Hardware Setup (Pinout)

Before running anything, please ensure your Arduino is wired as follows:

| Component | Arduino Pin | Notes |
| :--- | :--- | :--- |
| **NeoPixel Ring** | **3** | Moved from 6 |
| **Servo Tilt** (Head U/D) | **8** | |
| **Stepper Pan** (Head L/R) | **4, 6, 5, 7** | IN1, IN2, IN3, IN4 |
| **MAX7219 DIN** | **11** | MOSI |
| **MAX7219 CLK** | **13** | SCK |
| **MAX7219 CS** | **10** | SS |

> [!NOTE]
> If you need to change these pins, edit the `#define` section at the top of `Arduinos_file/arduino_controller.ino`.

## 2. Upload Firmware

1.  Open `Arduinos_file/arduino_controller.ino` in the Arduino IDE.
2.  Ensure you have the following libraries installed (via Library Manager):
    -   `Adafruit NeoPixel`
    -   `LedControl`
    -   `Servo` (Built-in)
3.  Select your board and port, then **Upload**.

## 3. Verify Functionality

I have created a test script to verify all components (Ring, Matrix, Servos).

Run the following command in your terminal:

```bash
python test_robot.py
```

> [!IMPORTANT]
> Ensure the `COM` port in `test_robot.py` matches your Arduino's port (default is `COM5`).

## 4. New Features

### Faces (8x8 Matrix)
The robot can now show more expressions:
-   **Happy** (`set_face_happy`)
-   **Neutral** (`set_face_neutral`)
-   **Sad** (`set_face_sad`)
-   **Angry** (`set_face_angry`) [NEW]
-   **Love** (`set_face_love`) [NEW]
-   **Surprise** (`set_face_surprise`) [NEW]

### Modes (LED Ring)
-   **Standby**: Breathing Cyan
-   **Listen**: Rotating Green
-   **Process**: Rainbow Wheel
-   **Talk**: Pulsing Purple/Blue

### Gestures
-   **Yes**: Nods head
-   **No**: Shakes head
-   **Sad**: Looks down and shakes head slightly
