from __future__ import annotations
from robot_arduino.states.base_state import BrainState
from robot_arduino.states.idle_state import IdleState
import time

class ConfigurationState(BrainState):
    """
    Stato iniziale di configurazione INTERATTIVA.
    Permette all'utente di:
    - Calibrare lo stepper ('a'/'d')
    - Accendere/Spegnere il ring ('2'/'3')
    - Confermare e uscire ('ok' o 'done') -> imposta centro e va in Idle.
    """

    def on_enter(self) -> None:
        print("\n" + "="*50)
        print(" [ConfigurationState] MODALITÀ CONFIGURAZIONE")
        print("="*50)
        print(" Comandi disponibili:")
        print("  'a'  -> Ruota Stepper +100 (Calibrazione)")
        print("  'd'  -> Ruota Stepper -100 (Calibrazione)")
        print("  '2'  -> Spegni LED Ring")
        print("  '3'  -> Accendi LED Ring")
        print("  'ok' -> CONFERMA CENTRO e avvia robot")
        print("="*50 + "\n")

        # Loop bloccante: il robot NON fa altro finché non si esce da qui.
        self._blocking_input_loop()

    def _blocking_input_loop(self):
        while True:
            try:
                cmd = input("Config > ").strip().lower()
                
                if not self.context.robot_client or not self.context.robot_client.ser:
                    print("ERRORE: RobotClient non connesso!")
                    continue

                if cmd == 'a':
                    self.context.robot_client.calibrate_right()
                    print(" -> Stepper +100")
                elif cmd == 'd':
                    self.context.robot_client.calibrate_left()
                    print(" -> Stepper -100")
                elif cmd == '2':
                    self.context.robot_client.turn_ring_off()
                    print(" -> Ring OFF")
                elif cmd == '3':
                    self.context.robot_client.turn_ring_on()
                    print(" -> Ring ON")
                elif cmd in ['ok', 'done', 'fine', 'exit']:
                    print(" -> Salvataggio Centro e Avvio...")
                    self.context.robot_client.set_stepper_center()
                    # Transizione a Idle
                    self.context.transition_to(IdleState())
                    return
                else:
                    print("Comando non riconosciuto. Usa: a, d, 2, 3, ok")
            except Exception as e:
                print(f"Errore input: {e}")

    def handle(self) -> None:
        pass
