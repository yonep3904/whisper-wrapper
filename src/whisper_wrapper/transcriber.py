from enum import StrEnum
from pathlib import Path
from typing import Literal

import torch
import whisper

type Device = Literal["cpu", "cuda"]


class ModelName(StrEnum):
    TINY = "tiny"
    BASE = "base"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE_V1 = "large-v1"
    LARGE_V2 = "large-v2"
    LARGE_V3 = "large-v3"
    TURBO = "turbo"

    # TINY_EN = "tiny.en"
    # BASE_EN = "base.en"
    # SMALL_EN = "small.en"
    # MEDIUM_EN = "medium.en"


class Transcriber:
    def __init__(
        self,
        model_name: ModelName,
        language: str | None = None,
        device: Device | None = None,
    ) -> None:
        self._model_name = model_name
        self._language = language
        self._device: Device = device or (
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self._model = whisper.load_model(
            self._model_name.value,
            device=self._device,
        )

    @property
    def device(self) -> Device:
        return self._device

    def transcribe(self, audio_path: Path) -> str:
        result = self._model.transcribe(
            str(audio_path),
            language=self._language,
            fp16=self._device == "cuda",
        )

        return str(result["text"]).strip()
