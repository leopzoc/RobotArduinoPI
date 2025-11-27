# ChatterBox Server Architecture

## Perché usiamo FastAPI?
Usiamo FastAPI per aggirare un **conflitto di versioni di Python**.

1.  **Il tuo progetto Robot (Main)** gira su **Python 3.10**.
    - Molte librerie del robot (e.g. `google-cloud-speech`, `scipy` vecchi, o altre dipendenze) sono installate e stabili su questa versione.
2.  **ChatterBox TTS** richiede **Python 3.11**.
    - È stato compilato e testato specificamente per funzionare con le nuove feature di Python 3.11 e le versioni recenti di PyTorch/Transformers che non sono compatibili con il tuo ambiente 3.10.

**Impossibile mischiare:** Non è possibile eseguire codice Python 3.10 e Python 3.11 nello stesso processo.
**Soluzione:** Creiamo due processi separati che si parlano.
- **Processo A (Main, Py3.10):** Il cervello del robot.
- **Processo B (Server, Py3.11):** La voce del robot.

FastAPI è il "telefono" che permette al Processo A di chiamare il Processo B.

## Come funziona?
L'architettura è a **Microservizi Locali**.

1.  **Avvio**: Quando selezioni "ChatterBox TTS" nel menu, il codice (`chatterbox_service.py`) controlla se il server è attivo.
2.  **Spawn**: Se il server non c'è, il codice lancia un comando nascosto che avvia `chatterbox_server.py` usando l'ambiente virtuale `venv_chatterbox` (quello con Python 3.11).
3.  **Richiesta**: Quando il robot deve parlare:
    - Il Main invia una richiesta HTTP POST a `http://127.0.0.1:8002/synthesize` con il testo e l'emozione.
    - Il Server (FastAPI) riceve il testo, lo passa al modello ChatterBox, genera l'audio e lo salva in un file temporaneo.
    - Il Server risponde con il percorso del file audio.
4.  **Riproduzione**: Il Main riceve il percorso e riproduce l'audio con `mpv`.

## Come si spegne?
Il sistema è progettato per gestirsi da solo, ma ecco i dettagli:

### Spegnimento Automatico
Quando chiudi il programma principale (`main.py`) con `Ctrl+C` o uscendo dal loop, il servizio `ChatterBoxTTSService` cerca di chiudere gentilmente il processo del server (tramite il distruttore `__del__`).

### Spegnimento Manuale (Forzato)
Se il programma principale crasha male o se il server rimane "appeso" (zombie), puoi spegnerlo manualmente dal terminale:

```bash
pkill -f chatterbox_server.py
```

Oppure cerca il processo e uccidilo:
```bash
ps aux | grep chatterbox
kill -9 <PID>
```

## Riassunto File
- `chatterbox_server.py`: Il server vero e proprio (gira con Python 3.11).
- `robot_arduino/services/tts_strategy/chatterbox_service.py`: Il client che sta nel tuo robot (gira con Python 3.10).
