import os
import speech_recognition as sr
import whisper
import torch
import asyncio
import edge_tts
import pygame
import re
from interfacce import ITextToSpeech, ISpeechToText, IAudioRecorder

# Costanti locali per la gestione file
TEMP_AUDIO_DIR = "temp_audio"
os.makedirs(TEMP_AUDIO_DIR, exist_ok=True)


class RegistratoreMicrofono(IAudioRecorder):
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microfono = sr.Microphone()
        # Calibrazione iniziale
        with self.microfono as source:
            print("Calibrazione microfono in corso...")
            self.recognizer.adjust_for_ambient_noise(source, duration=2)

    def ascolta(self, timeout: int = None, limite_frase: int = None) -> str:
        percorso_file = os.path.join(TEMP_AUDIO_DIR, "input_corrente.wav")
        with self.microfono as source:
            # Cattura l'audio; solleverà sr.WaitTimeoutError se scade il tempo
            audio = self.recognizer.listen(source, timeout=timeout, phrase_time_limit=limite_frase)

        with open(percorso_file, "wb") as f:
            f.write(audio.get_wav_data())

        return percorso_file


class WhisperSTT(ISpeechToText):
    def __init__(self, modello: str = "base"):
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"Caricamento Whisper ({modello}) su {device}...")
        self.model = whisper.load_model(modello, device=device)

    def trascrivi(self, file_audio: str, prompt_iniziale: str = "") -> str:
        if not os.path.exists(file_audio):
            return ""

        risultato = self.model.transcribe(
            audio=file_audio,
            language="it",
            initial_prompt=prompt_iniziale
        )
        # Ritorna il testo pulito
        return risultato["text"].strip()


class EdgeTTSAdapter(ITextToSpeech):
    def __init__(self, voce: str = "it-IT-DiegoNeural"):
        self.voce = voce
        self.file_output = os.path.join(TEMP_AUDIO_DIR, "output_corrente.mp3")
        if not pygame.mixer.get_init():
            pygame.mixer.init()

    def riproduci(self, testo: str) -> None:
        if not testo:
            return

        # Coroutine per generare l'audio
        async def _genera():
            communicate = edge_tts.Communicate(testo, self.voce)
            await communicate.save(self.file_output)

        asyncio.run(_genera())

        # Riproduzione bloccante (attende che finisca di parlare)
        try:
            pygame.mixer.music.load(self.file_output)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
            pygame.mixer.music.unload()
        except Exception as e:
            print(f"Errore riproduzione audio: {e}")