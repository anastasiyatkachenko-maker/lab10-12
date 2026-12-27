"""Завантаження та перевірка параметрів оброблення."""
import json
from pathlib import Path

DEFAULTS = {"sample_rate": 22050, "n_fft": 2048, "hop_length": 512,
            "n_mfcc": 13, "top_db": 30, "output_dir": "results"}


def load_settings(path="config.json"):
    """Повертає параметри: значення за замовчуванням + config.json."""
    settings = dict(DEFAULTS)
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        for name, value in data.items():
            if name in DEFAULTS:
                set_value(settings, name, value)
    except FileNotFoundError:
        print(f"[!] Файл {path} не знайдено, використано типові параметри.")
    except (ValueError, AttributeError) as error:
        print(f"[!] Помилка у {path}: {error}. Перевірте конфігурацію.")
    return settings


def set_value(settings, name, value):
    """Змінює один параметр із перевіркою коректності."""
    if name == "output_dir":
        settings[name] = str(value)
        return
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"параметр {name} має бути цілим числом") from None
    if number <= 0:
        raise ValueError(f"параметр {name} має бути додатним")
    settings[name] = number
