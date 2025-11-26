from typing import Optional

from faster_whisper import WhisperModel


class WhisperTranscriber:
    def __init__(self, model_size: str = "small"):
        self.model = WhisperModel(model_size, device="auto")

    def transcribe(self, file_path: str) -> Optional[str]:
        segments, _ = self.model.transcribe(file_path)
        text = " ".join([s.text for s in segments])
        return text.strip() or None
