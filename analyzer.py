"""Обчислення часових, спектральних і музичних характеристик."""
import librosa
import numpy as np

NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
# Профілі тональностей Крумгансл–Кесслера
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


class AudioAnalyzer:
    """Аналізує підготовлений AudioTrack."""

    def __init__(self, track, settings):
        self.track = track
        self.settings = settings
        self.series = {}      # часові ряди для графіків
        self.results = {}     # підсумкові числові показники

    def analyze(self):
        self._spectral()
        self._rhythm()
        self._tonality()
        return self.results

    def _spectral(self):
        y, sr = self.track.signal, self.track.rate
        n_fft, hop = self.settings["n_fft"], self.settings["hop_length"]
        magnitude = np.abs(librosa.stft(y, n_fft=n_fft, hop_length=hop))
        features = {
            "centroid": librosa.feature.spectral_centroid(S=magnitude, sr=sr)[0],
            "bandwidth": librosa.feature.spectral_bandwidth(S=magnitude, sr=sr)[0],
            "rolloff": librosa.feature.spectral_rolloff(S=magnitude, sr=sr)[0],
            "rms": librosa.feature.rms(S=magnitude, frame_length=n_fft)[0],
            "zcr": librosa.feature.zero_crossing_rate(y, frame_length=n_fft, hop_length=hop)[0],
        }
        self.series.update(features)
        self.series["spectrogram"] = librosa.amplitude_to_db(magnitude, ref=np.max)
        self.series["mfcc"] = librosa.feature.mfcc(
            y=y, sr=sr, n_mfcc=self.settings["n_mfcc"], n_fft=n_fft, hop_length=hop)
        self.results.update({
            "Тривалість, с": round(float(self.track.duration), 2),
            "Спектральний центроїд, Гц": round(float(features["centroid"].mean()), 1),
            "Ширина спектра, Гц": round(float(features["bandwidth"].mean()), 1),
            "Частота спаду (85 %), Гц": round(float(features["rolloff"].mean()), 1),
            "Середня енергія RMS": round(float(features["rms"].mean()), 4),
            "Частота переходів через нуль": round(float(features["zcr"].mean()), 4),
        })

    def _rhythm(self):
        y, sr, hop = self.track.signal, self.track.rate, self.settings["hop_length"]
        onset = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
        tempo, beats = librosa.beat.beat_track(onset_envelope=onset, sr=sr, hop_length=hop)
        self.series["onset"] = onset
        self.series["beats"] = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
        self.results["Темп, уд/хв"] = round(float(np.atleast_1d(tempo)[0]), 1)
        self.results["Кількість долей"] = int(len(beats))

    def _tonality(self):
        chroma = librosa.feature.chroma_cqt(
            y=self.track.signal, sr=self.track.rate,
            hop_length=self.settings["hop_length"])
        profile = chroma.mean(axis=1)
        if np.std(profile) < 1e-6:
            raise ArithmeticError("неможливо визначити тональність")
        scores = {}
        for shift, note in enumerate(NOTES):
            for mode, template in (("мажор", MAJOR), ("мінор", MINOR)):
                scores[f"{note} {mode}"] = np.corrcoef(profile, np.roll(template, shift))[0, 1]
        best = max(scores, key=scores.get)
        self.series["chroma"] = chroma
        self.series["chroma_mean"] = profile
        self.results["Тональність"] = best
        self.results["Коефіцієнт кореляції"] = round(float(scores[best]), 3)
