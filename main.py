import threading
import time
from interfacce import IMemoryVault, IAudioRecorder, ISpeechToText, ITextToSpeech
from memoria_obsidian import ObsidianVault
from motore_audio import RegistratoreMicrofono, WhisperSTT, EdgeTTSAdapter
from cervello_ia import MotoreOllama
from server_ui import JarvisWebController


class JarvisOrchestrator:
    def __init__(self,
                 vault: IMemoryVault,
                 registratore: IAudioRecorder,
                 stt: ISpeechToText,
                 tts: ITextToSpeech,
                 cervello: MotoreOllama(modello="qwen2.5"),
                 ui_controller: JarvisWebController):

        self.vault = vault
        self.registratore = registratore
        self.stt = stt
        self.tts = tts
        self.cervello = cervello
        self.ui = ui_controller

    def _saluto_iniziale(self, config: dict) -> str:
        from datetime import datetime
        ora = datetime.now().hour
        if 5 <= ora < 12:
            return config.get("saluto_mattina", "Buongiorno.")
        elif 12 <= ora < 18:
            return config.get("saluto_pomeriggio", "Buon pomeriggio.")
        elif 18 <= ora < 5:
            return config.get("saluto_sera", "Buonasera.")

    def avvia(self):
        # 1. Avvia il server UI in un thread separato
        threading.Thread(target=self.ui.avvia_server, daemon=True).start()
        time.sleep(2)  # Attende che Flask sia pronto

        print("\n=== J.A.R.V.I.S. ONLINE E IN ASCOLTO ===")

        while True:
            try:
                self.ui.cambia_stato("spento")
                print("\n💤 In attesa della Wake Word...")

                # Ascolto continuo senza limiti di tempo finché non sente qualcosa
                file_wake = self.registratore.ascolta(timeout=None, limite_frase=3)
                testo_wake = self.stt.trascrivi(file_wake, prompt_iniziale="wake up jarvis").lower()
                import re
                testo_wake = re.sub(r'[^a-z\s]', '', testo_wake)

                if any(x in testo_wake for x in ["wake up jarvis", "wake up jarv", "hey jarvis"]):
                    print("🔔 WAKE WORD RILEVATA!")

                    # 1. Carica il contesto da Obsidian (freschissimo)
                    config = self.vault.ottieni_configurazione()
                    saluto = self._saluto_iniziale(config)

                    # 2. Jarvis saluta (la UI passa in stato 'parlo')
                    self.ui.cambia_stato("parlo")
                    self.tts.riproduci(saluto)

                    # 3. Inizia il loop conversazionale attivo
                    conversazione_attiva = True
                    while conversazione_attiva:
                        self.ui.cambia_stato("ascolto")
                        print("\n🎤 In ascolto del comando...")

                        try:
                            # Finestra di 12 secondi per dare un comando
                            file_cmd = self.registratore.ascolta(timeout=12, limite_frase=15)
                            domanda = self.stt.trascrivi(file_cmd)

                            if len(domanda) > 2:
                                print(f"Simone: {domanda}")

                                # Controllo parola di congedo ("riposati" / "torna a dormire")
                                if config.get('sleep_word', 'riposati') in domanda.lower():
                                    self.ui.cambia_stato("parlo")
                                    self.tts.riproduci(config.get("congedo", "A presto."))
                                    conversazione_attiva = False
                                    break

                                # Elaborazione IA
                                self.ui.cambia_stato("parlo")  # Animazione caricamento/parlato
                                risposta = self.cervello.genera_risposta(
                                    istruzioni_sistema=config.get("istruzioni_ia", ""),
                                    domanda_utente=domanda
                                )
                                print(f"J.A.R.V.I.S.: {risposta}")
                                self.tts.riproduci(risposta)

                        except Exception as e:  # Timeout o silenzio
                            print("Nessun comando rilevato. Torno in standby.")
                            self.ui.cambia_stato("parlo")
                            self.tts.riproduci(config.get("congedo", "Sistemi in standby."))
                            conversazione_attiva = False

            except Exception as e:
                print(f"Errore nel loop principale: {e}")
                time.sleep(1)


# ==========================================
# BOOTSTRAP DELL'APPLICAZIONE (Dependency Injection)
# ==========================================
if __name__ == "__main__":
    # Percorso del tuo vero Cervello (il Vault Obsidian)
    PATH_VAULT = r"D:\RAG J\J.A.R.V.I.S"

    print("Inizializzazione dei moduli di sistema...")
    # 1. Inizializzazione Data Layer
    vault = ObsidianVault(PATH_VAULT)

    # 2. Inizializzazione Logica IA
    cervello = MotoreOllama(modello="llama3")

    # 3. Inizializzazione I/O Audio
    registratore = RegistratoreMicrofono()
    stt = WhisperSTT(modello="base")
    tts = EdgeTTSAdapter()

    # 4. Inizializzazione Presentation Layer (Web UI)
    ui_controller = JarvisWebController(vault)

    # 5. Assemblaggio finale
    jarvis = JarvisOrchestrator(vault, registratore, stt, tts, cervello, ui_controller)

    import webbrowser

    webbrowser.open("http://127.0.0.1:5000")

    # Avvio del reattore
    jarvis.avvia()