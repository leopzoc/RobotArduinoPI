# robot_arduino/states/idle_state.py
from __future__ import annotations
from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState
from robot_arduino.model.enums import BrainState as TypeOfState

from robot_arduino.commands.mode_commands import SetStandbyModeCommand
from robot_arduino.commands.face_commands import SetNeutralFaceCommand


WAKE_WORDS = ["ciao robot", "hey robot", "ok robot", "robot"]


class IdleState(BrainState):
    """
    Stato di idle: il robot è in attesa della Wake Word.
    """

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.IDLE)

        # LED / faccia per IDLE
        SetStandbyModeCommand(self.context.robot_client).execute()
        # SetNeutralFaceCommand(self.context.robot_client).execute() # Rimosso per mantenere l'ultima faccia

    def handle(self) -> None:
        """
        In IDLE ascoltiamo *solo* la wake word.
        Polling ogni 5 secondi:
        1. Dorme 5s (LED spento/standby).
        2. Ascolta per breve tempo.
        3. Se "robot" -> ListeningState.
        4. Altrimenti -> Loop.
        """
        import time
        
        # Loop infinito finché non troviamo la wake word
        while True:
            # 1) Dormiamo per 5 secondi (risparmio risorse / silenzio)
            # Potremmo voler spegnere il microfono o altro qui, ma per ora basta sleep.
            # Assicuriamoci che il robot sia in standby (già fatto in on_enter).
            # 1) Dormiamo per 5 secondi (risparmio risorse / silenzio)
            # Rimosso per ascolto continuo su richiesta utente
            # time.sleep(5.0)

            # 2) Ascoltiamo con timeout per gestire il reset della faccia
            # Se siamo appena entrati (o tornati da un loop), la faccia è quella "emotiva"
            # Proviamo ad ascoltare per 5 secondi.
            print("[IdleState] In ascolto (timeout 5s per reset faccia)...")
            text = self.context.listen(timeout=5.0)

            if not text:
                # Nessun parlato entro 5 secondi -> Reset faccia a NEUTRAL
                print("[IdleState] Timeout silenzio -> Reset faccia a NEUTRAL")
                SetNeutralFaceCommand(self.context.robot_client).execute()
                
                # Ora ascoltiamo all'infinito (o loop continuo)
                print("[IdleState] In ascolto continuo (faccia neutra)...")
                text = self.context.listen(timeout=None)
                
                if not text:
                    continue

            normalized = text.lower().strip()
            print(f"[IdleState] Sentito: '{normalized}'")

            # 3) Verifica presenza wake word
            # WAKE_WORDS = ["ciao robot", "hey robot", "ok robot", "robot"]
            # Per semplicità cerchiamo se una delle wake words è contenuta nella frase.
            
            found_ww = None
            for ww in WAKE_WORDS:
                if ww in normalized:
                    found_ww = ww
                    break
            
            if not found_ww:
                # Nessuna wake word -> torna a dormire
                continue

            print(f"[IdleState] Wake word '{found_ww}' rilevata!")

            # 4) Smart Wake Word: controlliamo se c'è testo DOPO la wake word
            # Esempio: "robot come stai" -> "come stai"
            # Esempio: "ciao robot" -> ""
            
            # Rimuoviamo la wake word dalla stringa
            # Nota: questo è un replace semplice, potrebbe rimuovere occorrenze multiple
            remaining_text = normalized.replace(found_ww, "", 1).strip()

            if len(remaining_text) > 3:
                # Se c'è abbastanza testo, assumiamo sia un comando diretto
                print(f"[IdleState] Comando diretto rilevato: '{remaining_text}'")
                from robot_arduino.states.thinking_state import ThinkingState
                self.context.transition_to(ThinkingState(remaining_text))
            else:
                # Se è solo "robot" o poco altro, andiamo in ListeningState
                print("[IdleState] Attendo comando vocale...")
                from robot_arduino.states.listening_state import ListeningState
                self.context.transition_to(ListeningState())
            
            return
