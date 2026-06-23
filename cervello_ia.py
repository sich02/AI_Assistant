import ollama


class MotoreOllama:
    """Gestisce la comunicazione con i modelli LLM locali tramite Ollama."""

    def __init__(self, modello: str = "llama3"):
        self.modello = modello
        print(f"Inizializzazione nucleo logico: {self.modello}")

    def genera_risposta(self, istruzioni_sistema: str, domanda_utente: str) -> str:
        """
        Invia il prompt contestualizzato al modello e restituisce la risposta.
        """
        # Strutturazione rigida del prompt per forzare il ruolo e la lingua
        prompt_completo = (
            f"SISTEMA: {istruzioni_sistema}\n"
            f"UTENTE: {domanda_utente}\n"
            f"Rispondi solo ed esclusivamente in italiano."
        )

        try:
            response = ollama.chat(
                model=self.modello,
                messages=[{'role': 'user', 'content': prompt_completo}]
            )
            return response['message']['content'].strip()

        except Exception as e:
            print(f"⚠️ Errore di connessione al nucleo Ollama: {e}")
            return "Mi scusi, sto riscontrando un'anomalia nei miei circuiti logici."

# Nota per il futuro: Se integrerai ChromaDB/FAISS per il RAG,
# potresti creare qui una classe `MotoreRAG` che estende o collabora con questa.