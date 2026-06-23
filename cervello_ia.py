import ollama


class MotoreOllama:
    """Gestisce la comunicazione con i modelli LLM locali tramite Ollama."""

    def __init__(self, modello: str = "qwen2.5"):
        self.modello = modello
        print(f"Inizializzazione nucleo logico: {self.modello} (Modalità Deterministica)")

    def genera_risposta(self, istruzioni_sistema: str, domanda_utente: str) -> str:
        """Invia il prompt contestualizzato al modello e restituisce la risposta."""

        prompt_completo = (
            f"SISTEMA: {istruzioni_sistema}\n"
            f"UTENTE: {domanda_utente}\n"
            f"Rispondi solo ed esclusivamente in italiano."
        )

        try:
            response = ollama.chat(
                model=self.modello,
                messages=[{'role': 'user', 'content': prompt_completo}],
                options={
                    "temperature": 0.1,  # Valore prossimo allo zero per eliminare le allucinazioni
                    "num_ctx": 4096  # Finestra di contesto ampliata per elaborare le note
                }
            )
            return response['message']['content'].strip()

        except Exception as e:
            print(f"⚠️ Errore di connessione al nucleo Ollama: {e}")
            return "Mi scusi, sto riscontrando un'anomalia nei miei circuiti logici."