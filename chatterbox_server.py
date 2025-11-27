import os
import sys

# Set PyTorch allocator config to avoid fragmentation
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import uvicorn
import torch
import tempfile
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pathlib import Path

# Add the site-packages of the venv to the path if not already there
# This script is intended to be run with the python executable of venv_chatterbox

import soundfile as sf
import numpy as np

try:
    from chatterbox import ChatterboxMultilingualTTS
except ImportError:
    print("Error: 'chatterbox' not found. Ensure you are running this with the correct virtual environment.")
    sys.exit(1)

app = FastAPI(title="Chatterbox TTS Server")

# Global TTS instance
tts = None
mood_conditionals = {}
# Initial device selection
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

class SynthesisRequest(BaseModel):
    text: str
    language: str = "it"
    mood: str = "neutral"
    exaggeration: float = 0.8 # Increased default for deeper emotions

class SynthesisResponse(BaseModel):
    audio_path: str

@app.on_event("startup")
async def startup_event():
    global tts, mood_conditionals, DEVICE
    print(f"Attempting to load Chatterbox Multilingual TTS on {DEVICE}...")
    
    try:
        try:
            tts = ChatterboxMultilingualTTS.from_pretrained(device=DEVICE)
            print(f"Chatterbox TTS loaded successfully on {DEVICE}.")
        except Exception as e:
            err_msg = str(e).lower()
            print(f"Caught exception: {type(e).__name__}")
            print(f"Error message: {err_msg}")
            if "out of memory" in err_msg:
                print(f"CUDA Out of Memory detected (in generic catch: {type(e).__name__}). Falling back to CPU.")
                DEVICE = "cpu"
                torch.cuda.empty_cache()
                tts = ChatterboxMultilingualTTS.from_pretrained(device=DEVICE)
                print("Chatterbox TTS loaded successfully on CPU.")
            else:
                print("Re-raising exception because 'out of memory' not found in message.")
                raise e
        
        # Pre-load moods
        mood_map = {
            "neutral": "resources/moods/Adrianormale-ottimizzato-v2.wav",
            "happy": "resources/moods/adriaFelice-ottimizzato-v2.wav",
            "sad": "resources/moods/adriaTriste-ottimizzato-v2.wav",
            "angry": "resources/moods/adriaArrabiata-ottimizzato-v2.wav",
        }
        
        print("Pre-loading mood conditionals...")
        for mood, path in mood_map.items():
            if os.path.exists(path):
                print(f"Processing mood: {mood} from {path}")
                try:
                    # Pre-calculate conditionals with default exaggeration
                    tts.prepare_conditionals(path, exaggeration=0.8)
                    # Store on CPU to save VRAM
                    mood_conditionals[mood] = tts.conds.to("cpu")
                except Exception as e:
                     if "out of memory" in str(e).lower():
                         print(f"OOM during mood processing for {mood}. Switching to CPU for this operation.")
                         torch.cuda.empty_cache()
                     else:
                         print(f"Error processing mood {mood}: {e}")
            else:
                print(f"Warning: Mood file not found: {path}")
        
        # Clear GPU cache after loading
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
            
        print(f"Pre-loaded {len(mood_conditionals)} moods (stored on CPU).")
        
    except Exception as e:
        print(f"Failed to load Chatterbox TTS: {e}")
        # Print full traceback for debugging
        import traceback
        traceback.print_exc()
        sys.exit(1)

@app.post("/synthesize", response_model=SynthesisResponse)
async def synthesize(request: SynthesisRequest):
    global tts, mood_conditionals, DEVICE
    if not tts:
        raise HTTPException(status_code=500, detail="TTS model not initialized")

    try:
        target_mood = request.mood.lower()
        
        # Use cached conditionals if available
        if target_mood in mood_conditionals:
            # Move to GPU for inference ONLY if we are using CUDA
            conds = mood_conditionals[target_mood]
            if DEVICE == "cuda":
                tts.conds = conds.to(DEVICE)
            else:
                tts.conds = conds # Already on CPU
                
            audio_prompt = None # Signal to use existing conds
            print(f"Synthesizing text: '{request.text}' | Mood: {target_mood} (Cached)")
        else:
            # Fallback to neutral if specific mood not found, or handle as error
            # For now, let's fallback to neutral if available, otherwise error
            if "neutral" in mood_conditionals:
                conds = mood_conditionals["neutral"]
                if DEVICE == "cuda":
                    tts.conds = conds.to(DEVICE)
                else:
                    tts.conds = conds
                audio_prompt = None
                print(f"Synthesizing text: '{request.text}' | Mood: {target_mood} not found, using Neutral (Cached)")
            else:
                 # If no cached moods at all (unlikely if setup is correct), we might fail or need to load on the fly
                 # But since we moved mood_map to startup, we can't load on the fly easily unless we duplicate logic.
                 # Let's assume at least one mood loaded.
                 raise HTTPException(status_code=404, detail=f"Mood '{target_mood}' not found and no default available.")

        audio_tensor = tts.generate(
            text=request.text,
            language_id=request.language,
            audio_prompt_path=audio_prompt,
            exaggeration=request.exaggeration # Use requested exaggeration (defaults to 0.8)
        )
        
        # Convert to numpy
        audio_data = audio_tensor.squeeze().cpu().numpy()
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            sf.write(tmp.name, audio_data, tts.sr)
            audio_path = tmp.name
        
        return SynthesisResponse(audio_path=audio_path)

    except Exception as e:
        print(f"Synthesis error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health():
    return {"status": "ok", "device": DEVICE}

if __name__ == "__main__":
    # Run on a specific port, e.g., 8002 to avoid conflicts
    uvicorn.run(app, host="127.0.0.1", port=8002)
