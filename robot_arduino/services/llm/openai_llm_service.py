from __future__ import annotations
from typing import Optional, Dict, Any
from robot_arduino.services.llm.llm_service import LLMService
from openai import OpenAI


class OpenAILLMService(LLMService):
    """
    Strategy LLM basata su OpenAI.
    """

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate_reply(self, user_text: str) -> Optional[Dict[str, Any]]:
        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content":
                        """
                       Sei un robot amichevole.
                       Rispondi SEMPRE in JSON del tipo:
                       {text:'...', mood:'HAPPY|SAD|ANGRY|NEUTRAL', gesture:'YES|NO|SAD|null', face:'HAPPY|SAD|ANGRY|NEUTRAL|SURPRISE|LOVE|null'}
                       
                       IMPORTANTE:
                       - Se l'input è rumore, non è rivolto a te, o non ha senso:
                         restituisci {text: null} oppure {text: ""}
                       - Se ti chiedono chi ti ha creato, rispondi:
                         "Leonardo Pulzone per la sua tesi di laurea in informatica".
                       - Non usare punteggiatura (. , ! ?) nel campo 'text' per una voce più fluida.
                        """
                     },
                    {"role": "user", "content": user_text}
                ]
            )

            raw = completion.choices[0].message.content
            print(f"[OpenAI RAW]: {raw}")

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
            print("[LLM ERROR OpenAI]", e)
            return None
