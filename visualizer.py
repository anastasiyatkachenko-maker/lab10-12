"""Побудова та збереження графіків."""
from pathlib import Path

import librosa
import librosa.display
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .analyzer import NOTES


class AudioVisualizer:
    """Створює графіки за результатами AudioAnalyzer."""

    def __init__(self, analyzer, folder):
        self.analyzer = analyzer
        self.folder = Path(folder)

    def plot_all(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        return [self._waveform(), self._spectrogram(), self._features(),
                self._chroma(), self._mfcc()]

    def _save(self, figure, name):
        path = self.folder / name
        figure.tight_layout()
        figure.savefig(path, dpi=130)
        plt.close(figure)
        return path

    def _times(self, values):
        a = self.analyzer
        return librosa.times_like(values, sr=a.track.rate, hop_length=a.settings["hop_length"])

    def _waveform(self):
        a = self.analyzer
        figure, ax = plt.subplots(figsize=(10, 3.5))
        librosa.display.waveshow(a.track.signal, sr=a.track.rate, ax=ax, label="сигнал")
        ax.vlines(a.series["beats"], -1, 1, color="red", alpha=0.5,
                  linestyle="--", label="долі")
        ax.set(title="Осцилограма та ритмічні долі", xlabel="Час, с", ylabel="Амплітуда")
        ax.grid(alpha=0.3)
        ax.legend(loc="upper right")
        return self._save(figure, "waveform.png")

    def _heatmap(self, data, title, ylabel, name, **options):
        a = self.analyzer
        figure, ax = plt.subplots(figsize=(10, 4))
        image = librosa.display.specshow(
            data, sr=a.track.rate, hop_length=a.settings["hop_length"],
            x_axis="time", ax=ax, **options)
        ax.set(title=title, xlabel="Час, с", ylabel=ylabel)
        figure.colorbar(image, ax=ax)
        return self._save(figure, name)

    def _spectrogram(self):
        return self._heatmap(self.analyzer.series["spectrogram"], "Спектрограма, дБ",
                             "Частота, Гц", "spectrogram.png", y_axis="log")

    def _chroma(self):
        return self._heatmap(self.analyzer.series["chroma"], "Хромаграма",
                             "Нота", "chromagram.png", y_axis="chroma")

    def _mfcc(self):
        return self._heatmap(self.analyzer.series["mfcc"], "MFCC-коефіцієнти",
                             "Номер коефіцієнта", "mfcc.png")

    def _features(self):
        s = self.analyzer.series
        figure, (top, bottom) = plt.subplots(2, 1, figsize=(10, 5.5))
        top.plot(self._times(s["centroid"]), s["centroid"], label="центроїд")
        top.plot(self._times(s["rolloff"]), s["rolloff"], label="спад 85 %")
        top.set(title="Спектральні характеристики", ylabel="Частота, Гц")
        bottom.bar(NOTES, s["chroma_mean"], label="середня інтенсивність")
        bottom.set(title="Розподіл енергії за нотами", xlabel="Нота", ylabel="Інтенсивність")
        for ax in (top, bottom):
            ax.grid(alpha=0.3)
            ax.legend(loc="upper right")
        top.set_xlabel("Час, с")
        return self._save(figure, "features.png")
