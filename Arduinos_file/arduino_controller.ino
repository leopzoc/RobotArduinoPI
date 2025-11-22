/**
 * Robot Arduino Controller
 * ------------------------
 * Controls:
 * - NeoPixel Ring (Status indication)
 * - MAX7219 8x8 Matrix (Facial expressions)
 * - Stepper Motor (Pan/Head Horizontal)
 * - Servo (Tilt/Head Vertical)
 * 
 * Protocol (Serial 115200):
 * Modes: 'S' (Standby), 'L' (Listen), 'E' (Process/Think), 'T' (Talk)
 * Faces: 'H' (Happy), 'F' (Neutral), 'B' (Sad), 'A' (Angry), 'V' (Love), 'O' (Surprise)
 * Gestures: 'Y' (Yes), 'N' (No), 'D' (Down/Sad)
 */

#include <Adafruit_NeoPixel.h>
#include <LedControl.h>
#include <Servo.h>
#include <Stepper.h>

// --- PIN DEFINITIONS ---
#define PIN_NEOPIXEL    3   // Moved from 6 to avoid conflict with Stepper
#define PIN_SERVO_TILT  8

// Stepper Pins (IN1, IN3, IN2, IN4 sequence for Stepper.h)
// Note: Stepper.h usually expects IN1, IN2, IN3, IN4. 
// But 28BYJ-48 often needs 1-3-2-4 sequence or specific wiring.
// User specified: 4, 6, 5, 7. We will use that order.
#define PIN_STEP_IN1    4 //verde
#define PIN_STEP_IN2    6 //blu
#define PIN_STEP_IN3    5 //viola
#define PIN_STEP_IN4    7 //grigio

// MAX7219 Pins
#define PIN_DIN         11//nero
#define PIN_CLK         13//bianco
#define PIN_CS          10//giallo

// --- CONFIGURATION ---
#define NUM_PIXELS      16
#define BRIGHTNESS      30
#define STEPS_PER_REV   2048 // 28BYJ-48 is often 2048 steps/rev in 4-step mode
// User said 4096 in constructor, so we will use that.
#define STEPPER_STEPS   4096 

// --- OBJECTS ---
Adafruit_NeoPixel strip(NUM_PIXELS, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800);
LedControl lc = LedControl(PIN_DIN, PIN_CLK, PIN_CS, 1);
Servo servoTilt;
Stepper myStepper(STEPPER_STEPS, PIN_STEP_IN1, PIN_STEP_IN2, PIN_STEP_IN3, PIN_STEP_IN4);

// --- BITMAPS (8x8) ---
const byte FACE_HAPPY[8] = { 0b00111100, 0b01000010, 0b10100101, 0b10000001, 0b10100101, 0b10011001, 0b01000010, 0b00111100 };
const byte FACE_NEUTRAL[8] = { 0b00111100, 0b01000010, 0b10100101, 0b10000001, 0b10111101, 0b10000001, 0b01000010, 0b00111100 };
const byte FACE_SAD[8] = { 0b00111100, 0b01000010, 0b10100101, 0b10000001, 0b10011001, 0b10100101, 0b01000010, 0b00111100 };
const byte FACE_ANGRY[8] = { 0b10000001, 0b01000010, 0b00100100, 0b00000000, 0b00111100, 0b01000010, 0b01000010, 0b00111100 };
const byte FACE_LOVE[8] = { 0b01100110, 0b11111111, 0b11111111, 0b11111111, 0b01111110, 0b00111100, 0b00011000, 0b00000000 };
const byte FACE_SURPRISE[8] = { 0b00111100, 0b01000010, 0b10100101, 0b10000001, 0b10011001, 0b10011001, 0b01000010, 0b00111100 };

// --- CLASSES ---

class RingController {
  public:
    enum Mode { STANDBY, LISTEN, PROCESS, TALK };
    
    void begin() {
      strip.begin();
      strip.setBrightness(BRIGHTNESS);
      strip.show();
    }

    void setMode(Mode m) {
      currentMode = m;
      step = 0;
      lastUpdate = 0;
      strip.fill(0, 0, NUM_PIXELS);
      strip.show();
    }

    void update() {
      unsigned long now = millis();
      switch (currentMode) {
        case STANDBY:
          if (now - lastUpdate > 20) {
            float val = (exp(sin(millis()/2000.0*PI)) - 0.36787944)*108.0;
            uint8_t brightness = map(val, 0, 255, 5, 50);
            strip.setBrightness(brightness);
            for(int i=0; i<NUM_PIXELS; i++) strip.setPixelColor(i, strip.Color(0, 255, 255));
            strip.show();
            lastUpdate = now;
          }
          break;
        case LISTEN:
          if (now - lastUpdate > 60) {
            strip.setBrightness(BRIGHTNESS);
            strip.clear();
            for(int i=0; i<3; i++) {
               int pos = (step + i) % NUM_PIXELS;
               strip.setPixelColor(pos, strip.Color(0, 255, 0));
            }
            strip.show();
            step++;
            lastUpdate = now;
          }
          break;
        case PROCESS:
          if (now - lastUpdate > 20) {
            strip.setBrightness(BRIGHTNESS);
            for(int i=0; i<NUM_PIXELS; i++) strip.setPixelColor(i, wheel((i * 256 / NUM_PIXELS + step) & 255));
            strip.show();
            step += 2;
            lastUpdate = now;
          }
          break;
        case TALK:
          if (now - lastUpdate > 50) {
             strip.setBrightness(BRIGHTNESS);
             int intensity = random(0, NUM_PIXELS);
             strip.clear();
             int center = NUM_PIXELS / 2;
             int width = map(intensity, 0, NUM_PIXELS, 0, NUM_PIXELS/2);
             for(int i=0; i<=width; i++) {
               strip.setPixelColor((center + i) % NUM_PIXELS, strip.Color(100, 0, 255));
               strip.setPixelColor((center - i + NUM_PIXELS) % NUM_PIXELS, strip.Color(100, 0, 255));
             }
             strip.show();
             lastUpdate = now;
          }
          break;
      }
    }

  private:
    Mode currentMode = STANDBY;
    unsigned long lastUpdate = 0;
    int step = 0;

    uint32_t wheel(byte WheelPos) {
      WheelPos = 255 - WheelPos;
      if(WheelPos < 85) return strip.Color(255 - WheelPos * 3, 0, WheelPos * 3);
      if(WheelPos < 170) { WheelPos -= 85; return strip.Color(0, WheelPos * 3, 255 - WheelPos * 3); }
      WheelPos -= 170; return strip.Color(WheelPos * 3, 255 - WheelPos * 3, 0);
    }
};

class FaceController {
  public:
    void begin() {
      lc.shutdown(0, false);
      lc.setIntensity(0, 2);
      lc.clearDisplay(0);
      showFace(FACE_NEUTRAL);
    }
    void showFace(const byte* faceData) {
      for(int i=0; i<8; i++) lc.setRow(0, i, faceData[i]);
    }
};

class MotionController {
  public:
    void begin() {
      servoTilt.attach(PIN_SERVO_TILT);
      myStepper.setSpeed(8); // 8 RPM
      center();
    }

    void center() {
      servoTilt.write(90);
      // Stepper is relative, so we assume current pos is center or we don't move it.
    }

    void doYes() {
      // Nod: Tilt Up/Down
      for(int i=0; i<3; i++) {
        servoTilt.write(70); delay(150);
        servoTilt.write(110); delay(150);
      }
      servoTilt.write(90);
    }

    void doNo() {
      // Shake: Stepper Left/Right
      // 4096 steps/rev. 1/8 turn = 512 steps.
      // Move Left
      myStepper.step(-512);
      delay(200);
      // Move Right (back to center + right)
      myStepper.step(1024);
      delay(200);
      // Back to center
      myStepper.step(-512);
    }

    void doSad() {
      servoTilt.write(120); // Look down
      delay(500);
      // Small shake
      myStepper.step(-200); delay(300);
      myStepper.step(400); delay(300);
      myStepper.step(-200);
      delay(1000);
      servoTilt.write(90);
    }

    void update() {
      // Non-blocking stepper movement requires AccelStepper library.
      // With standard Stepper.h, step() is blocking.
      // For this simple robot, blocking gestures are acceptable.
    }
};

// --- MAIN INSTANCES ---
RingController ring;
FaceController face;
MotionController motion;

void setup() {
  Serial.begin(115200);
  ring.begin();
  face.begin();
  motion.begin();
  Serial.println("Robot Controller Ready");
}

void loop() {
  ring.update();
  motion.update();

  if (Serial.available() > 0) {
    char cmd = Serial.read();
    
    if (cmd == 'S') ring.setMode(RingController::STANDBY);
    else if (cmd == 'L') ring.setMode(RingController::LISTEN);
    else if (cmd == 'E') ring.setMode(RingController::PROCESS);
    else if (cmd == 'T') ring.setMode(RingController::TALK);
    
    else if (cmd == 'H') face.showFace(FACE_HAPPY);
    else if (cmd == 'F') face.showFace(FACE_NEUTRAL);
    else if (cmd == 'B') face.showFace(FACE_SAD);
    else if (cmd == 'A') face.showFace(FACE_ANGRY);
    else if (cmd == 'V') face.showFace(FACE_LOVE);
    else if (cmd == 'O') face.showFace(FACE_SURPRISE);
    
    else if (cmd == 'Y') motion.doYes();
    else if (cmd == 'N') motion.doNo();
    else if (cmd == 'D') motion.doSad();
  }
}
