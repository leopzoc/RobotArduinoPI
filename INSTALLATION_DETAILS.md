# Dettagli Installazione e Requisiti

Questo documento riassume tutti i passaggi eseguiti, le dipendenze installate, i modelli utilizzati e la configurazione dell'ambiente per il progetto **RobotArduinoPI**.

## 1. Ambiente di Sistema

*   **Sistema Operativo**: Linux (Ubuntu 22.04 LTS o compatibile)
*   **Versione Python**: `3.10.12`

### Pacchetti di Sistema (APT)
I seguenti pacchetti sono stati installati tramite `apt` per supportare le librerie Python (in particolare per l'audio e il TTS):

```bash
sudo apt update
sudo apt install python3-venv portaudio19-dev mpv espeak-ng ffmpeg
```

*   `python3-venv`: Per creare l'ambiente virtuale.
*   `portaudio19-dev`: Richiesto da `PyAudio` per l'input/output audio (microfono).
*   `mpv`: Player audio a bassa latenza utilizzato da `CoquiXTTSService` per riprodurre la voce generata.
*   `espeak-ng` / `ffmpeg`: Spesso richiesti come dipendenze di backend per librerie TTS e manipolazione audio.

## 2. Configurazione Python

### Ambiente Virtuale
È stato creato un ambiente virtuale per isolare le dipendenze:

```bash
# Creazione
python3 -m venv venv

# Attivazione
source venv/bin/activate
```

### Dipendenze Python (PIP)
Il file `requirements.txt` è stato aggiornato con le versioni esatte di tutte le librerie installate (output di `pip freeze`).

Le librerie principali includono:

*   **`TTS==0.22.0`**: Libreria Coqui TTS per la sintesi vocale offline.
*   **`torch==2.5.1`**: PyTorch.
*   **`SpeechRecognition==3.14.4`**: Per il riconoscimento vocale (STT).
*   **`PyAudio==0.2.14`**: Per catturare l'audio dal microfono.
*   **`google-generativeai==0.8.5`**: SDK per Google Gemini (LLM).
*   **`openai==2.8.1`**: SDK compatibile con DeepSeek (LLM).
*   **`elevenlabs==2.24.0`**: SDK per ElevenLabs.
*   **`pyserial==3.5`**: Per la comunicazione seriale con Arduino.

**Comando di installazione:**
```bash
pip install -r requirements.txt
```

*Nota: L'installazione di `TTS` e `torch` può richiedere tempo e scaricare diversi GB di dipendenze.*

## 3. Modelli e Servizi Utilizzati

### Text-to-Speech (TTS)
1.  **Coqui XTTS v2** (Locale/Offline - Default)
    *   **Nome Modello**: `tts_models/multilingual/multi-dataset/xtts_v2`
    *   **Download**: Il modello viene scaricato automaticamente al primo avvio nella directory cache di TTS (solitamente `~/.local/share/tts`).
    *   **Funzionamento**: Utilizza un file audio di riferimento (`reference_audio.wav` o mood specifici) per clonare la voce.
2.  **ElevenLabs** (Cloud - Opzionale)
    *   **Modello**: `eleven_v3`
    *   **Voce ID**: `sKbNSlHXq99bttvf8rRF` (configurabile).

### Large Language Models (LLM)
1.  **DeepSeek** (Cloud)
    *   **Modello**: `deepseek-chat`
    *   **Libreria**: `openai` (client compatibile).
2.  **Google Gemini** (Cloud)
    *   **Modello**: `gemini-1.5-flash`
    *   **Libreria**: `google-generativeai`.

### Speech-to-Text (STT)
1.  **Google Speech Recognition**
    *   **Libreria**: `SpeechRecognition` (usa le API Google Speech gratuite/limitate o keyless).

## 4. Variabili d'Ambiente

Per utilizzare i servizi cloud, è necessario impostare le chiavi API. Il file `main.py` le cerca nelle variabili d'ambiente o le richiede in input:

*   `GEMINI_API_KEY`: Per Google Gemini.
*   `DEEPSEEK_API_KEY`: Per DeepSeek.
*   `ELEVEN_API_KEY`: Per ElevenLabs.

Esempio di export:
```bash
export DEEPSEEK_API_KEY="sk-..."
export GEMINI_API_KEY="AIza..."
```

## 5. Riepilogo Installazione Completa

Per replicare l'installazione da zero:

1.  **Installare pacchetti di sistema:**
    ```bash
    sudo apt update && sudo apt install -y python3-venv portaudio19-dev mpv espeak-ng ffmpeg
    ```

2.  **Clonare/Scaricare il progetto.**

3.  **Creare e attivare venv:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

4.  **Installare dipendenze:**
    ```bash
    pip install --upgrade pip
    pip install -r requirements.txt
    ```

5.  **Avviare il robot:**
    ```bash
    python main.py
    ```
