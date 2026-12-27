"""Синтез тестових записів із наперед відомими темпом і тональністю."""
from pathlib import Path

import numpy as np
import soundfile as sf

# назва: (темп, акорди I–IV–V–I як MIDI-номери нот)
TRACKS = {
    "c_major_120": (120, [(60, 64, 67), (65, 69, 72), (67, 71, 74), (60, 64, 67)]),
    "a_minor_90": (90, [(57, 60, 64), (62, 65, 69), (64, 68, 71), (57, 60, 64)]),
    "g_major_100": (100, [(55, 59, 62), (60, 64, 67), (62, 66, 69), (55, 59, 62)]),
}


def create_demo_files(folder="data", rate=22050):
    folder = Path(folder)
    folder.mkdir(exist_ok=True)
    rng = np.random.default_rng(17)
    paths = []
    for name, (bpm, chords) in TRACKS.items():
        beat = int(rate * 60 / bpm)
        t = np.arange(beat) / rate
        parts = []
        for chord in chords * 2:
            for _ in range(4):                     # чотири долі на акорд
                tone = sum(np.sin(2 * np.pi * 440 * 2 ** ((n - 69) / 12) * t) for n in chord)
                click = rng.standard_normal(beat) * np.exp(-t * 60)   # удар
                parts.append(0.18 * tone * np.exp(-t * 3) + 0.4 * click)
        signal = np.concatenate(parts)
        path = folder / f"{name}.wav"
        sf.write(path, 0.9 * signal / np.abs(signal).max(), rate)
        paths.append(path)
    return paths
