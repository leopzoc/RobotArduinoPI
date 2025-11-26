# Robot Arduino PI - Walkthrough

This guide explains how to set up and run the Robot Arduino PI project with the new configurable services.

## Prerequisites

> [!IMPORTANT]
> You must install `portaudio19-dev` for the microphone and audio playback to work.
> Run: `sudo apt install portaudio19-dev`

## Environment Setup

1.  **Activate Virtual Environment**:
    ```bash
    source venv/bin/activate
    ```

2.  **Install Dependencies** (if not already done):
    ```bash
    pip install -r requirements.txt
    ```
    *Note: If `pyaudio` fails to install, ensure you have installed `portaudio19-dev` as mentioned above.*

## Configuration

You can configure the services by editing the variables at the top of `main.py` or by setting environment variables.

### Option 1: Edit `main.py`

Open `main.py` and change the following lines:

```python
    # --- CONFIGURAZIONE SERVIZI ---
    # Scegli quale LLM usare: "GEMINI" o "DEEPSEEK"
    SELECTED_LLM = "DEEPSEEK"
    # Scegli quale TTS usare: "ELEVENLABS" o "COQUI"
    SELECTED_TTS = "COQUI"
    # ------------------------------
```

### Option 2: Environment Variables

You can override the defaults without changing the code (if you modify the code to read env vars for these defaults, currently they are hardcoded in the variables, but the API keys are read from env vars).

**API Keys**:
Ensure you have the following API keys set in your environment or be ready to enter them when prompted:
- `GEMINI_API_KEY` (if using Gemini)
- `DEEPSEEK_API_KEY` (if using DeepSeek)
- `ELEVEN_API_KEY` (if using ElevenLabs)

## Running the Robot

To start the robot:

```bash
python main.py
```

## Troubleshooting

- **`ModuleNotFoundError: No module named 'speech_recognition'`**: This usually means `pyaudio` failed to install. Install `portaudio19-dev` and try `pip install -r requirements.txt` again.
- **`mpv not found`**: If using Coqui TTS, you need `mpv` installed: `sudo apt install mpv`.
