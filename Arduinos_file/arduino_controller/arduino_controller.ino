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
//#include <Servo.h>
#include <Stepper.h>

// --- PIN DEFINITIONS ---
#define PIN_NEOPIXEL    3
#define PIN_SERVO_TILT  9 // SPOSTATO SU PIN 9 PER HARDWARE PWM (Timer1)

//-- Stepper Pins --
#define PIN_STEP_IN1    4 //verde
#define PIN_STEP_IN2    6 //blu
#define PIN_STEP_IN3    5 //viola
#define PIN_STEP_IN4    7 //grigio

// MAX7219 Pins - Disply 8x8
#define PIN_DIN         11
#define PIN_CLK         13
#define PIN_CS          10



// --- CONFIGURATION ---
#define NUM_PIXELS      16 //cerchio led
#define BRIGHTNESS      30


#define STEPS_PER_REV   2048

#define PIN_STEP_IN1    4
#define PIN_STEP_IN2    5
#define PIN_STEP_IN3    6
#define PIN_STEP_IN4    7

void(* Riavvia)(void) = 0;


bool ringEnabled = true;

// ---Hardwere---
Stepper myStepper(STEPS_PER_REV,
                  PIN_STEP_IN1,
                  PIN_STEP_IN2,
                  PIN_STEP_IN3,
                  PIN_STEP_IN4);



// --- HARDWARE SERVO CLASS (Timer1 on Pin 9) ---
class HardwareServo {
  public:
    void attach(int pin) {
      if (pin != 9) return; // Solo Pin 9 supportato
      pinMode(9, OUTPUT);
      // Timer1: Fast PWM, ICR1=TOP, Prescaler 8
      // 16MHz/8 = 2MHz (0.5us tick)
      // 50Hz = 20ms = 40000 ticks
      TCCR1A = _BV(COM1A1) | _BV(WGM11);
      TCCR1B = _BV(WGM13) | _BV(WGM12) | _BV(CS11);
      ICR1 = 39999;
    }
    void write(int angle) {
      angle = constrain(angle, 0, 180);
      // 0.5us per tick.
      // 544us = 1088 ticks, 2400us = 4800 ticks
      OCR1A = map(angle, 0, 180, 1088, 4800);
    }
    int read() {
      return map(OCR1A, 1088, 4800, 0, 180);
    }
    bool attached() { return true; }
    void detach() {
       TCCR1A &= ~_BV(COM1A1);
       pinMode(9, INPUT);
    }
};

Adafruit_NeoPixel strip(NUM_PIXELS, PIN_NEOPIXEL, NEO_GRB + NEO_KHZ800); //cerchio led
LedControl lc = LedControl(PIN_DIN, PIN_CLK, PIN_CS, 1); // Display 8x8
HardwareServo servoTilt; //servo Per SI



// --- BITMAPS (8x8) ---
const byte FACE_HAPPY[8] = {0x20, 0x4E, 0x8E, 0x80, 0x80, 0x8E, 0x4E, 0x20};
const byte FACE_NEUTRAL[8] = {0x00,0x4E,0x4E,0x40,0x40,0x4E,0x4E,0x00};
const byte FACE_SAD[8] = {0x00,0x8E,0x4E,0x40,0x40,0x8E,0x0E,0x00};
const byte FACE_ANGRY[8] = {0x01,0x1A,0x9A,0x40,0x40,0x9A,0x1A,0x01};
const byte FACE_LOVE[8] = {0x02, 0x07, 0x4F, 0x9E, 0x9E, 0x4F, 0x07, 0x02};
const byte FACE_SURPRISE[8] = { 0x00,0x46,0xA6,0xA0,0xA0,0xA6,0x46,0x00 };
const byte* currentGlobalFace = FACE_NEUTRAL; // Variabile globale per la faccia corrente

class FaceController {
  public:
    void begin() {
      lc.shutdown(0, false);
      lc.setIntensity(0, 2);
      lc.clearDisplay(0);
      showFace(FACE_NEUTRAL);
    }
    void showFace(const byte* faceData) {
      currentGlobalFace = faceData; // Aggiorna la variabile globale
      for(int i=0; i<8; i++) lc.setRow(0, i, faceData[i]);
    }
    void turn(){
      if(set){
      lc.shutdown(0,false);
      set = false;
    }
      else{
           lc.shutdown(0,true);
           set = true;

      }
    }

    void restoreLastFace() {
      if (currentGlobalFace != nullptr) {
        // Ridisegna l'ultima faccia salvata usando la variabile globale
        for(int i=0; i<8; i++) lc.setRow(0, i, currentGlobalFace[i]);
      }
    }

  private:
    bool set = true;
};

class RingController {
  public:
    enum Mode { STANDBY, LISTEN, PROCESS, TALK, ERROR };

    void bindServo(HardwareServo& s, int pin) {
      // Non necessario con Hardware PWM
    }

    void begin() {
      strip.begin();
      strip.setBrightness(BRIGHTNESS);
      safeShow();
    }

    void setMode(Mode m) {
      currentMode = m;
      step = 0;
      lastUpdate = 0;

      // reset parametri TALK
      speak_head = 0;
      speak_dir  = +1;
      speak_last = 0;

      strip.fill(0, 0, NUM_PIXELS);
      safeShow();
    }

    void fadeAll(uint8_t amount) {
      for (int i = 0; i < NUM_PIXELS; i++) {
        uint32_t c = strip.getPixelColor(i);
        uint8_t r = (uint8_t)((c >> 16) & 0xFF);
        uint8_t g = (uint8_t)((c >>  8) & 0xFF);
        uint8_t b = (uint8_t)(c & 0xFF);

        r = (r * amount) / 255;
        g = (g * amount) / 255;
        b = (b * amount) / 255;

        strip.setPixelColor(i, r, g, b);
      }
    }

    void update() {
      unsigned long now = millis();
      if(!turnoff){
      switch (currentMode) {
        case STANDBY:
          if (now - lastUpdate > 20) {
            float val = (exp(sin(millis() / 2000.0 * PI)) - 0.36787944) * 108.0;
            uint8_t brightness = map(val, 0, 255, 5, 50);
            strip.setBrightness(brightness);
            for (int i = 0; i < NUM_PIXELS; i++) {
              strip.setPixelColor(i, strip.Color(255, 255, 255)); // BIANCO
            }
            safeShow();
            lastUpdate = now;
          }
          break;
        case LISTEN:
          if (now - lastUpdate > 20) {
            // tempo in secondi
            float t = now / 1000.0f;

            // sinusoide 0..1 (frequenza ~1 Hz)
            float k = (sin(t * 2.0f * PI * 1.0f) + 1.0f) * 0.5f;

            // intensità blu tra 30 e 255
            uint8_t intensity = (uint8_t)(30 + k * 225.0f);

            strip.setBrightness(BRIGHTNESS);
            for (int i = 0; i < NUM_PIXELS; i++) {
              strip.setPixelColor(i, strip.Color(0, intensity, intensity)); // blu pulsante
            }
            safeShow();
            lastUpdate = now;
          }
          break;


        case PROCESS:
          if (now - lastUpdate > 20) {
            strip.setBrightness(BRIGHTNESS);
            for (int i = 0; i < NUM_PIXELS; i++) {
              strip.setPixelColor(i, wheel((i * 256 / NUM_PIXELS + step) & 255));
            }
            safeShow();
            step += 2;
            lastUpdate = now;
          }
          break;

        case TALK:
          if (now - speak_last > SPEAK_SPEED) {

            speak_last = now;
            strip.setBrightness(BRIGHTNESS);

            // scia morbida
            fadeAll(220);

            int head = speak_head;
            int tail = (SPEAK_MIN > head + 1) ? 0 : head - (SPEAK_MIN - 1);

            // barra verde con gradiente
            for (int i = tail; i <= head; i++) {
              float k = float(i - tail + 1) / (head - tail + 1 + 0.0001f); // 0..1
              uint8_t gg = (uint8_t)(255 * k);
              int idx = (i + NUM_PIXELS) % NUM_PIXELS;
              strip.setPixelColor(idx, strip.Color(0, gg, 0));
            }

            safeShow();

            // movimento avanti ↔ indietro
            speak_head += speak_dir;

            if (speak_head >= NUM_PIXELS - 1) {
              speak_head = NUM_PIXELS - 1;
              speak_dir  = -1;
            }
            if (speak_head <= 0) {
              speak_head = 0;
              speak_dir  = +1;
            }
          }
          break;
        case ERROR:
              if (now - lastUpdate > 20) {

              strip.setBrightness(255);

               // lampeggio tremolante
               bool flash = random(0, 10) > 3;   // 70% flash, 30% pausa

              if (flash) {
               // ring rosso molto violento con "vibrazioni"
              for (int i = 0; i < NUM_PIXELS; i++) {
              int shake = random(-40, 40);  // piccolo disturbo
              int red = constrain(200 + shake, 0, 255);
              strip.setPixelColor(i, strip.Color(red, 0, 0));
               }
              } else {
               // buio improvviso → effetto shock
               strip.clear();
             }

        safeShow();
        lastUpdate = now;
      }
    break;
      }
    }
  }



    void TURNOFF(){
        strip.setBrightness(0);
        safeShow();
        turnoff = true;

    }
    void TURNON() {
        strip.setBrightness(BRIGHTNESS);
        safeShow();
        turnoff = false;

    }

  private:
    Mode currentMode = STANDBY;
    unsigned long lastUpdate = 0;
    int step = 0;
    bool turnoff = false;

    // parametri TALK
    int speak_head = 0;
    int speak_dir = +1;
    unsigned long speak_last = 0;

    static const int SPEAK_MIN   = 6;   // lunghezza minima barra
    static const int SPEAK_SPEED = 70;  // velocità (ms)

    uint32_t wheel(byte WheelPos) {
      WheelPos = 255 - WheelPos;
      if (WheelPos < 85) {
        return strip.Color(255 - WheelPos * 3, 0, WheelPos * 3);
      }
      if (WheelPos < 170) {
        WheelPos -= 85;
        return strip.Color(0, WheelPos * 3, 255 - WheelPos * 3);
      }
      WheelPos -= 170;
      return strip.Color(WheelPos * 3, 255 - WheelPos * 3, 0);
    }

    //Servo* _servo = nullptr;
    //int _servoPin = -1;

    void safeShow() {
      // Con Hardware PWM non serve staccare il servo!
      strip.show();
    }
};




class StepperController {
  public:
    StepperController(Stepper &s) : stepper(s) {}

    void begin(int rpm) {
      stepper.setSpeed(rpm);
      posSteps  = 0;
      hasCenter = false;
      stepsRemaining = 0;
    }

    void calibrate(long offsetSteps = 0) {
      if (!hasCenter && offsetSteps != 0) {
        moveWithoutCenter(offsetSteps);
      }
    }

    void moveWithoutCenter(long steps) {
      stepsRemaining += steps;
    }

    void moveRelative(long steps) {
      stepsRemaining += steps;
      posSteps += steps;
    }

    void goToCenter() {
      if (!hasCenter) return;
      if (posSteps == 0) return;
      moveRelative(-posSteps);
    }

    void update() {
      if (stepsRemaining != 0) {
        if (stepsRemaining > 0) {
          stepper.step(1);
          stepsRemaining--;
        } else {
          stepper.step(-1);
          stepsRemaining++;
        }
      } else {
        // Se il movimento è finito, gestiamo la logica dello shake
        if (shakeState != 0) {
          handleShakeLogic();
        } else {
           // Se siamo fermi e non c'è shake, assicuriamoci che sia spento (opzionale, ma sicuro)
           // stop();
        }
      }
    }

    bool isMoving() {
      return stepsRemaining != 0 || shakeState != 0;
    }

    void shakeNo(int times, int ampSteps, int speed) {
      stepper.setSpeed(speed);
      shakeReps = times;
      shakeAmp = ampSteps;
      shakeState = 1; // Inizia sequenza
      moveRelative(-shakeAmp); // Sinistra
    }

    long getPosition()  const { return posSteps; }
    bool isCalibrated() const { return hasCenter; }
    bool isAtCenter()   const { return hasCenter && posSteps == 0; }

    void setHasCenter_on_True() {
      hasCenter = true;
      posSteps  = 0;
    }

    void setHasCenter_on_False() {
      hasCenter = false;
    }

    void stop() {
      // Spegni tutti i pin dello stepper per evitare surriscaldamento e jitter
      digitalWrite(PIN_STEP_IN1, LOW);
      digitalWrite(PIN_STEP_IN2, LOW);
      digitalWrite(PIN_STEP_IN3, LOW);
      digitalWrite(PIN_STEP_IN4, LOW);
    }

  private:
    Stepper &stepper;
    long posSteps  = 0;
    bool hasCenter = false;
    long stepsRemaining = 0;

    // Variabili per Shake
    int shakeState = 0; // 0: Idle, 1: Left, 2: Right, 3: Center
    int shakeReps = 0;
    int shakeAmp = 0;

    void handleShakeLogic() {
      switch (shakeState) {
        case 1: // Finito movimento a Sinistra
          shakeState = 2;
          moveRelative(shakeAmp * 2); // Vai a Destra
          break;
        case 2: // Finito movimento a Destra
          shakeReps--;
          if (shakeReps > 0) {
            shakeState = 1;
            moveRelative(-shakeAmp * 2); // Torna a Sinistra
          } else {
            shakeState = 3;
            moveRelative(-shakeAmp); // Torna al Centro
          }
          break;
        case 3: // Finito ritorno al Centro
          shakeState = 0; // Fine
          stop(); // Spegni bobine
          break;
      }
    }


};








class ServoYesController {
  public:
    ServoYesController(HardwareServo &servo, int pin, int centerAngle = 90, int amplitude = 20, int stepDelayMs = 20)
      : servo(servo), pin(pin), centerAngle(centerAngle), amplitude(amplitude), stepDelayMs(stepDelayMs) {}

    void begin() {
      if (!attached) {
        servo.attach(pin);
        attached = true;
      }
      currentAngle = centerAngle;
      servo.write(currentAngle);
      targetAngle = centerAngle;
      state = IDLE;
    }

    void nodYes(int times = 1) {
      if (!attached) begin();
      remainingNods = times;
      state = TO_DOWN;
      targetAngle = centerAngle + amplitude;
    }

    void update() {
      if (state == IDLE) return;

      unsigned long now = millis();

      if (state == HOLDING) {
        // Mantieni la posizione per 300ms per essere sicuri
        if (now - holdStartTime > 300) {
           state = IDLE;
           servo.detach();
           attached = false;
        }
        return;
      }

      if (now - lastMoveTime >= stepDelayMs) {
        lastMoveTime = now;

        if (currentAngle < targetAngle) currentAngle++;
        else if (currentAngle > targetAngle) currentAngle--;

        servo.write(currentAngle);

        if (currentAngle == targetAngle) {
          handleStateTransition();
        }
      }
    }

    void setSpeedDelay(int ms) { stepDelayMs = ms; }
    void setAmplitude(int a) { amplitude = a; }

    void moveTo(int angle, int speed = -1) {
      if (speed != -1) stepDelayMs = speed;
      targetAngle = angle;
      if (!attached) {
        servo.attach(pin);
        attached = true;
      }
      state = TO_TARGET;
    }

    int getCurrentAngle() { return currentAngle; }

    bool isMoving() { return state != IDLE; }

  private:
    HardwareServo &servo;
    int pin;
    int centerAngle;
    int amplitude;
    int stepDelayMs;
    bool attached = false;
    int currentAngle = 90;
    int targetAngle = 90;
    unsigned long lastMoveTime = 0;
    int remainingNods = 0;

    enum State { IDLE, TO_DOWN, TO_UP, TO_CENTER, TO_TARGET, HOLDING };
    State state = IDLE;
    unsigned long holdStartTime = 0;

    void handleStateTransition() {
      switch (state) {
        case TO_DOWN:
          state = TO_UP;
          targetAngle = centerAngle - amplitude;
          break;
        case TO_UP:
          state = TO_CENTER;
          targetAngle = centerAngle;
          break;
        case TO_CENTER:
          remainingNods--;
          if (remainingNods > 0) {
            state = TO_DOWN;
            targetAngle = centerAngle + amplitude;
          } else {
            // Invece di IDLE, andiamo in HOLDING per dare tempo al servo di arrivarci
            state = HOLDING;
            holdStartTime = millis();
          }
          break;
        case TO_TARGET:
          // Anche qui, aspettiamo un attimo prima di staccare
          state = HOLDING;
          holdStartTime = millis();
          break;
      }
    }
};






FaceController face;
RingController ring;
StepperController steppyCtrl(myStepper);

ServoYesController tiltCtrl(servoTilt, PIN_SERVO_TILT,
                            75,   // centro
                            8,    // ampiezza RIDOTTA (era 15)
                            10);  // velocità

class EmotionManager {
  public:
    void update() {
      unsigned long now = millis();

      switch (currentEmotion) {
        case DISAPPOINTMENT:
          // Sequenza: Faccia Triste -> Servo Giù -> Shake No -> Reset
          if (step == 0) {
            face.showFace(FACE_SAD);
            tiltCtrl.moveTo(105, 20); // Guarda in basso (meno estremo di 110)
            lastUpdate = now;
            step = 1;
          } else if (step == 1) {
            if (now - lastUpdate > 800) { // Aspetta un po' che scenda
              // Shake No mentre guarda in basso
              steppyCtrl.shakeNo(2, 60, 8); // Movimento breve e lento
              lastUpdate = now;
              step = 2;
            }
          } else if (step == 2) {
             // Aspetta che finisca lo shake (stimato) o semplicemente tempo
             if (now - lastUpdate > 2500) {
               tiltCtrl.moveTo(75, 10); // Torna su
               step = 3;
             }
          } else if (step == 3) {
             // Fine
             currentEmotion = NONE;
          }
          break;

        case HAPPINESS:
          // Sequenza: Faccia Felice -> Nod Veloce + Shake Veloce (TUTTO RIDOTTO)
          if (step == 0) {
            face.showFace(FACE_HAPPY);
            tiltCtrl.setSpeedDelay(5); // Veloce
            tiltCtrl.setAmplitude(12); // Ridotto da 20
            tiltCtrl.nodYes(3);

            steppyCtrl.shakeNo(3, 80, 15); // Ridotto da 150

            step = 1;
          } else if (step == 1) {
             if (now - lastUpdate > 3000) {
               tiltCtrl.setSpeedDelay(10); // Reset velocità
               tiltCtrl.setAmplitude(8);   // Reset ampiezza default
               currentEmotion = NONE;
             }
          }
          break;

        case NONE:
          break;
      }
    }

    void trigger(int emotionId) {
      currentEmotion = emotionId;
      step = 0;
      lastUpdate = millis();
    }

    static const int NONE = 0;
    static const int DISAPPOINTMENT = 1;
    static const int HAPPINESS = 2;

  private:
    int currentEmotion = 0;
    int step = 0;
    unsigned long lastUpdate = 0;
};

EmotionManager emotions;




void setup() {
  Serial.begin(115200);
  face.begin();
  //ring.bindServo(servoTilt, PIN_SERVO_TILT); // Non serve più
  ring.begin();
  steppyCtrl.begin(6);

  tiltCtrl.begin();   // servo va al centro
}



void resetAfterMove() {
  face.restoreLastFace(); // Ripristina l'ultima faccia impostata
  steppyCtrl.stop();
  // tiltCtrl si stacca da solo
}

bool wasMoving = false;

void loop() {
    bool isMoving = tiltCtrl.isMoving() || steppyCtrl.isMoving();

    // Disattiva aggiornamento Ring se QUALCUNO si muove
    if (!isMoving) {
      ring.update();
    }

    steppyCtrl.update();
    tiltCtrl.update();
    emotions.update(); // Added this line

    // Rileva fine movimento
    if (wasMoving && !isMoving) {
      resetAfterMove();
    }
    wasMoving = isMoving;


  // put your main code here, to run repeatedly:

    if (Serial.available() > 0) {
    char cmd = Serial.read();

    if (cmd == 'S') ring.setMode(RingController::STANDBY);
    else if (cmd == 'L') ring.setMode(RingController::LISTEN);
    else if (cmd == 'E') ring.setMode(RingController::PROCESS);
    else if (cmd == 'T') ring.setMode(RingController::TALK);
    else if (cmd == 'X') ring.setMode(RingController::ERROR);
    else if (cmd == '2') ring.TURNOFF();
    else if (cmd == '3') ring.TURNON();
    else if (cmd == 'H') face.showFace(FACE_HAPPY);
    else if (cmd == 'F') face.showFace(FACE_NEUTRAL);
    else if (cmd == 'B') face.showFace(FACE_SAD);
    else if (cmd == 'A') face.showFace(FACE_ANGRY);
    else if (cmd == 'V') face.showFace(FACE_LOVE);
    else if (cmd == 'O') face.showFace(FACE_SURPRISE);
    else if (cmd == 'a') steppyCtrl.calibrate(100);
    else if (cmd == 'd') steppyCtrl.calibrate(-100);
    else if (cmd == 'Y') tiltCtrl.nodYes(2);
    else if (cmd == '1') face.turn();

    // Nuovi Comandi
    else if (cmd == 'N') steppyCtrl.shakeNo(2, 60, 10); // No Normale (Ridotto)
    else if (cmd == 'n') steppyCtrl.shakeNo(4, 100, 15); // No Forte (Ridotto)
    else if (cmd == 'y') { tiltCtrl.setAmplitude(15); tiltCtrl.setSpeedDelay(5); tiltCtrl.nodYes(4); } // Si Forte (Ridotto da 25)
    else if (cmd == 'D') emotions.trigger(EmotionManager::DISAPPOINTMENT); // Delusione
    else if (cmd == 'J') emotions.trigger(EmotionManager::HAPPINESS); // Felicità
    else if (cmd == 'R') Riavvia();
    else if (cmd == 'C') steppyCtrl.setHasCenter_on_True();
    else if (cmd == 'c') steppyCtrl.setHasCenter_on_False();


  }

}




