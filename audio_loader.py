"""Імпорт та підготовка аудіоданих."""
from pathlib import Path

import librosa
import numpy as np

FORMATS = {".wav", ".flac", ".ogg", ".mp3"}


class AudioTrack:
    """Один аудіозапис: завантаження, очищення, нормалізація."""

    def __init__(self, path, settings):
        self.path = Path(path)
        self._settings = settings
        self._signal = None
        self._rate = settings["sample_rate"]

    @property
    def signal(self):
        if self._signal is None:
            raise RuntimeError("аудіофайл ще не завантажено")
        return self._signal

    @property
    def rate(self):
        return self._rate

    @property
    def duration(self):
        return len(self.signal) / self._rate

    def load(self):
        """Читає файл, зводить у моно та змінює частоту дискретизації."""
        if not self.path.is_file():
            raise FileNotFoundError(f"файл не знайдено: {self.path}")
        if self.path.suffix.lower() not in FORMATS:
            raise ValueError(f"непідтримуваний формат: {self.path.suffix}")
        try:
            signal, self._rate = librosa.load(
                self.path, sr=self._settings["sample_rate"], mono=True)
        except Exception as error:
            raise ValueError(f"файл пошкоджений або не є аудіо: {self.path.name}") from error
        self._signal = signal
        self._validate()
        return self

    def prepare(self):
        """Обрізає тишу на краях і нормалізує амплітуду."""
        trimmed, _ = librosa.effects.trim(self.signal, top_db=self._settings["top_db"])
        self._signal = librosa.util.normalize(trimmed)
        self._validate()
        return self

    def _validate(self):
        if self._signal.size < self._settings["n_fft"]:
            raise ValueError("запис порожній або занадто короткий")
        if not np.any(np.abs(self._signal) > 1e-4):
            raise ValueError("запис містить лише тишу")
