from __future__ import annotations
from typing import Optional, Dict, Any

from openai import OpenAI
import json  # <-- IMPORT NECESSARIO QUI

import sys
import os
# Add project root to sys.path to allow running this script directly
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))

from robot_arduino.services.llm.llm_service import LLMService


class DeepSeekLLMService(LLMService):
    """
    Strategy LLM basata su DeepSeek (API compatibile OpenAI-style).
    """

    def __init__(self, api_key: str, model: str = "deepseek-chat"):
        # DeepSeek usa la stessa interfaccia di OpenAI ma con base_url diverso
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com"  # <-- fondamentale
        )
        self.model = model

    def generate_reply(self, user_text: str) -> Optional[Dict[str, Any]]:
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """
Sei hal9000 ma piu cattivo.
Rispondi SEMPRE in JSON valido con doppi apici, del tipo:
{"text": "...", "mood": "HAPPY|SAD|ANGRY|NEUTRAL", "gesture": "YES|NO|SAD|JOY|STRONG_YES|STRONG_NO|null", "face": "HAPPY|SAD|ANGRY|NEUTRAL|SURPRISE|LOVE|null"}

IMPORTANTE:
- Usa SEMPRE doppi apici (") per chiavi e valori.
- Se l'input è rumore, non è rivolto a te, o non ha senso:
  restituisci {"text": null} oppure {"text": ""}
- Se ti chiedono chi ti ha creato, rispondi:
  "Leonardo Pulzone per la sua tesi di laurea in informatica".
- Non aggiungere mai testo fuori dal JSON, niente spiegazioni.
- Non usare punteggiatura (. , ! ?) nel campo 'text' per una voce più fluida.
"""
                    },
                    {"role": "user", "content": user_text},
                ],
            )

            raw = completion.choices[0].message.content
            print(f"[DeepSeek RAW]: {raw}")

            # Pulizia markdown ```json ... ```
            cleaned = raw.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            
            cleaned = cleaned.strip()

            reply = json.loads(cleaned)
            return reply

        except Exception as e:
            print("[LLM ERROR DeepSeek]", e)
            return None


# ---------------------------------------------------------------
#     TEST MANUALE (ESEGUI IL FILE PER PROVARLO)
# ---------------------------------------------------------------
if __name__ == "__main__":
    print("=== TEST DEEPSEEK LLM ===")

    # ⚠️ METTI QUI LA TUA DEEPSEEK API KEY
    API_KEY = ""

    llm = DeepSeekLLMService(api_key=API_KEY, model="deepseek-chat")


    while True:
        user_input = input("scrivi:")

        print("Invio al modello DeepSeek...")
        result = llm.generate_reply(user_input)

        if result is None:
            print("❌ Nessuna risposta (errore)")
        else:
            print("\n=== RISPOSTA ===")
            print(json.dumps(result, indent=4, ensure_ascii=False))
