from abc import ABC, abstractmethod
from typing import List, Dict, Any


class ITextToSpeech(ABC):
    """Contratto per la sintesi vocale (TTS)"""

    @abstractmethod
    def riproduci(self, testo: str) -> None:
        pass


class ISpeechToText(ABC):
    """Contratto per il riconoscimento vocale (STT)"""

    @abstractmethod
    def trascrivi(self, file_audio: str, prompt_iniziale: str = "") -> str:
        pass


class IAudioRecorder(ABC):
    """Contratto per la registrazione dal microfono"""

    @abstractmethod
    def ascolta(self, timeout: int = None, limite_frase: int = None) -> str:
        """Restituisce il percorso del file audio temporaneo generato"""
        pass


class IMemoryVault(ABC):
    """Contratto per l'accesso al database (Obsidian/RAG)"""

    @abstractmethod
    def ottieni_configurazione(self) -> Dict[str, Any]:
        pass

    @abstractmethod
    def ottieni_tasks_attivi(self) -> List[str]:
        pass