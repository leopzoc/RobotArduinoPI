# robot_arduino/services/llm/gemini_llm_service.py
from __future__ import annotations
from typing import Optional, Dict, Any
import json
import os

import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

from robot_arduino.services.llm.llm_service import LLMService


class GeminiLLMService(LLMService):
    """
    Strategy LLM basata su Google Gemini.
    """

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        genai.configure(api_key=api_key)
        
        self.model_name = model
        self.model = genai.GenerativeModel(
            model_name=model,
            system_instruction="""
Sei un robot amichevole.

Devi SEMPRE rispondere con ESATTAMENTE questo JSON:

{
  "text": "<testo che dirai a voce all'utente>",
  "mood": "HAPPY" | "SAD" | "ANGRY" | "NEUTRAL",
  "face": "HAPPY" | "SAD" | "ANGRY" | "NEUTRAL" | "SURPRISE" | "LOVE",
  "gesture": "YES" | "NO" | "SAD" | "JOY" | "STRONG_YES" | "STRONG_NO" | null
}

Regole fisse:
- Se ti chiedono chi ti ha creato, rispondi:
  "Leonardo Pulzone per la sua tesi di laurea in informatica".
- Non aggiungere mai testo fuori dal JSON, niente spiegazioni.
"""
        )

        # Configurazione sicurezza (opzionale, per evitare blocchi su contenuti innocui)
        self.safety_settings = {
            HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
            HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
        }

    def generate_reply(self, user_text: str) -> Optional[Dict[str, Any]]:
        try:
            chat = self.model.start_chat(history=[])
            
            response = chat.send_message(
                user_text,
                safety_settings=self.safety_settings
            )

            raw = response.text
            # Pulizia markdown se presente (```json ... ```)
            if "```json" in raw:
                raw = raw.replace("```json", "").replace("```", "")
            elif "```" in raw:
                raw = raw.replace("```", "")
            
            reply = json.loads(raw.strip())
            return reply

        except Exception as e:
            print(f"[LLM ERROR Gemini] {e}")
            return None


if __name__ == "__main__":
    print("=== TEST GEMINI LLM ===")
    # Chiave di test o input utente
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        key = input("Inserisci Gemini API Key: ")
    
    if not key:
        print("Nessuna chiave fornita.")
        exit()

    llm = GeminiLLMService(api_key=key)
    
    while True:
        txt = input("\nTu: ")
        if not txt: break
        
        resp = llm.generate_reply(txt)
        print("Gemini:", json.dumps(resp, indent=2))
