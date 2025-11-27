# robot_arduino/states/listening_state.py
from __future__ import annotations

from robot_arduino.states.base_state import BrainState
from robot_arduino.model.enums import BrainState as TypeOfState


class ListeningState(BrainState):
    """
    Stato di ascolto: il robot ascolta l'utente.
    """

    def on_enter(self) -> None:
        self.context.set_logical_state(TypeOfState.LISTENING)
        # Command animazione "sto ascoltando"
        from robot_arduino.commands.mode_commands import SetListenModeCommand
        from robot_arduino.commands.face_commands import SetNeutralFaceCommand
        SetListenModeCommand(self.context.robot_client).execute()
        SetNeutralFaceCommand(self.context.robot_client).execute()

    def handle(self) -> None:
        from robot_arduino.states.thinking_state import ThinkingState
        from robot_arduino.states.idle_state import IdleState

        user_text = self.context.listen(timeout=5.0)

        if user_text is None or user_text.strip() == "":
            self.context.transition_to(IdleState())
            return

        self.context.transition_to(ThinkingState(user_text))


if __name__ == "__main__":
    import time
    from robot_arduino.robot_client import RobotClient
    from robot_arduino.services.stt_strategy.google_recognizer_service import GoogleRecognizerService

    # Mock del Context (RobotBrain)
    class MockBrain:
        def __init__(self):
            print(">> Init MockBrain")
            self.robot_client = RobotClient(port="/dev/ttyACM0") # Prova a connettersi davvero
            try:
                self.robot_client.connect()
            except Exception as e:
                print(f"Non connesso a Arduino: {e}")
                # Mock dei metodi se non connesso
                self.robot_client.set_listen = lambda: print(">> [MOCK] LED: LISTEN MODE")
            
            # Inizializza il riconoscitore reale
            self.recognizer = GoogleRecognizerService(language="it-IT")

        def set_logical_state(self, state):
            print(f">> Logical State set to: {state}")

        def listen(self, timeout=None):
            print(f">> Listening (Google STT) for {timeout}s...")
            # Usa il servizio reale
            # Nota: il metodo listen del brain di solito chiama recognizer.listen()
            # che a sua volta chiama listen_and_recognize() nella nostra implementazione
            return self.recognizer.listen_and_recognize()

        def transition_to(self, state):
            print(f">> Transitioning to: {state}")

    print("=== TEST LISTENING STATE ===")
    brain = MockBrain()
    state = ListeningState()
    state.context = brain

    print("\n--- Calling on_enter() ---")
    state.on_enter()

    print("\n--- Calling handle() ---")
    state.handle()
    
    # Chiudiamo seriale se aperta
    if brain.robot_client.ser and brain.robot_client.ser.is_open:
        brain.robot_client.close()
