# Report Struttura Progetto RobotArduinoPI

## 1. Panoramica dell'Architettura
Il progetto segue un'architettura ibrida **Python-Arduino**:
- **Python (Robot Brain):** Gestisce la logica di alto livello, l'intelligenza artificiale (LLM), il riconoscimento vocale (STT) e la sintesi vocale (TTS). Agisce come il "cervello".
- **Arduino (Robot Controller):** Gestisce l'hardware di basso livello (motori, LED, display) ed esegue i comandi ricevuti via seriale. Agisce come il "corpo".

---

## 2. Design Pattern Utilizzati

Il progetto fa un uso estensivo di design pattern consolidati per mantenere il codice modulare e manutenibile.

### A. State Pattern (Gestione del Comportamento)
Utilizzato per gestire il flusso logico del robot.
- **Context:** `RobotBrain` mantiene il riferimento allo stato corrente.
- **State Interface:** `BrainState` definisce l'interfaccia comune.
- **Concrete States:**
  - `IdleState`: In attesa di attivazione.
  - `ListeningState`: Ascolta l'input vocale.
  - `ThinkingState`: Elabora la risposta con l'LLM.
  - `SpeakingState`: Parla e muove il robot.
  - `ErrorState`: Gestione errori.

### B. Facade Pattern (Astrazione Hardware)
- **Class:** `RobotClient`
- **Scopo:** Nasconde la complessità della comunicazione seriale (`pyserial`) e dei protocolli di byte. Il resto dell'applicazione chiama metodi semplici come `set_face_happy()` o `do_yes()`, senza preoccuparsi di baud rate o codici ASCII.

### C. Command Pattern (Incapsulamento Azioni)
Utilizzato per disaccoppiare la logica di decisione dall'esecuzione dei comandi hardware.
- **Classi:** `SetHappyFaceCommand`, `DoYesGestureCommand`, `SetListenModeCommand`, ecc.
- **Funzionamento:** I comandi vengono istanziati con il `RobotClient` e poi eseguiti. Questo permette potenzialmente di creare code di comandi o macro complesse.

### D. Strategy Pattern (Servizi Intercambiabili)
Utilizzato per i servizi AI, permettendo di cambiare provider senza toccare la logica principale.
- **TTS (Text-to-Speech):** `TTSService` (interfaccia) -> `ElevenLabsTTSService`, `AzureTTSService`, `CoquiXTTSService`.
- **STT (Speech-to-Text):** `RecognizerService`.
- **LLM (Large Language Model):** `LLMService`.

---

## 3. Interazione tra le Classi

### Flusso Principale (The Loop)
1. **`RobotBrain`** inizia in `IdleState`.
2. Quando attivato (es. hotword), transita in **`ListeningState`**.
3. **`ListeningState`** usa `RecognizerService` per ottenere testo dall'audio.
4. Transizione a **`ThinkingState`**.
   - Invia comando visivo: `SetProcessModeCommand` -> `RobotClient` -> Arduino (LED blu rotanti).
   - Chiama `LLMService` per generare una risposta.
5. Transizione a **`SpeakingState`**.
   - Riceve il payload (testo, emozione, gesture).
   - Chiama `RobotClient` per impostare la faccia (`SetHappyFaceCommand`) e la gesture (`DoYesGestureCommand`).
   - Chiama `TTSService` per generare l'audio.
6. Ritorno a **`IdleState`**.

### Lato Arduino (`arduino_controller.ino`)
Il codice Arduino è strutturato in classi C++ per isolare i componenti:
- **`RingController`**: Gestisce l'anello NeoPixel e le animazioni di stato (Standby, Listen, Process, Talk).
- **`FaceController`**: Gestisce la matrice LED 8x8 per le espressioni facciali.
- **`MotionController`**: Gestisce i movimenti della testa (Servo per tilt, Stepper per pan).
- **`loop()`**: Legge la seriale e smista i comandi a singolo carattere ('H', 'Y', 'L', ecc.) ai controller specifici.
