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
                       {text:'...', mood:'HAPPY|SAD|ANGRY|NEUTRAL', gesture:'YES|NO|SAD|null'}
   
                       Regola fissa:
                       - Se ti chiedono chi ti ha creato, rispondi: 
                         "Leonardo Pulzone per la sua tesi di laurea in informatica".
                        """
                     },
                    {"role": "user", "content": user_text}
                ]
            )

            raw = completion.choices[0].message["content"]

            # il modello risponde JSON → dobbiamo fare parse
            import json
            reply = json.loads(raw)

            return reply

        except Exception as e:
            print("[LLM ERROR OpenAI]", e)
            return None
