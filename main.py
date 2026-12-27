"""Аналіз аудіофайлів із використанням librosa (варіант 17)."""
import argparse
import sys
from pathlib import Path

from modules.analyzer import AudioAnalyzer
from modules.audio_loader import FORMATS, AudioTrack
from modules.demo_data import create_demo_files
from modules.exporter import save_csv, save_json, save_pdf
from modules.settings import load_settings, set_value
from modules.visualizer import AudioVisualizer

MENU = """
 АНАЛІЗ АУДІОФАЙЛІВ 
1 - створити демонстраційні записи
2 - проаналізувати один файл
3 - порівняти всі файли з папки
4 - змінити параметри
0 - вихід"""


def analyze_file(path, settings):
    """Повний цикл: завантаження -> підготовка -> аналіз."""
    print(f"-> Завантаження: {Path(path).name}")
    track = AudioTrack(path, settings).load().prepare()
    print("-> Аналіз сигналу...")
    analyzer = AudioAnalyzer(track, settings)
    analyzer.analyze()
    return analyzer


def process_one(path, settings):
    analyzer = analyze_file(path, settings)
    for name, value in analyzer.results.items():
        print(f"   {name:<30} {value}")
    folder = Path(settings["output_dir"]) / Path(path).stem
    print("-> Побудова графіків...")
    images = AudioVisualizer(analyzer, folder).plot_all()
    row = {"Файл": Path(path).name, **analyzer.results}
    save_csv([row], folder / "features.csv")
    save_json([row], folder / "features.json")
    save_pdf(row, images, folder / "report.pdf")
    print(f"[OK] Графіки, CSV, JSON і PDF збережено у {folder}")


def compare_folder(folder, settings):
    folder = Path(folder)
    if not folder.is_dir():
        raise FileNotFoundError(f"папку не знайдено: {folder}")
    files = sorted(p for p in folder.iterdir() if p.suffix.lower() in FORMATS)
    if not files:
        raise ValueError("у папці немає аудіофайлів")
    rows = []
    for path in files:
        try:       # помилка в одному файлі не зупиняє оброблення інших
            rows.append({"Файл": path.name, **analyze_file(path, settings).results})
        except (OSError, ValueError, ArithmeticError) as error:
            print(f"[ПОМИЛКА] {error}")
    if not rows:
        raise ValueError("жоден файл не вдалося обробити")
    print(f"\n{'Файл':<20}{'Темп':>8}  {'Тональність':<12}{'Центроїд, Гц':>13}")
    for row in rows:
        print(f"{row['Файл']:<20}{row['Темп, уд/хв']:>8}  {row['Тональність']:<12}"
              f"{row['Спектральний центроїд, Гц']:>13}")
    output = Path(settings["output_dir"])
    output.mkdir(parents=True, exist_ok=True)
    save_csv(rows, output / "comparison.csv")
    save_json(rows, output / "comparison.json")
    print(f"[OK] Порівняння збережено у {output}")


def change_settings(settings):
    for name, value in settings.items():
        print(f"   {name} = {value}")
    name = input("Назва параметра: ").strip()
    if name not in settings:
        raise ValueError(f"невідомий параметр: {name}")
    set_value(settings, name, input("Нове значення: ").strip())
    print(f"[OK] {name} = {settings[name]}")


def menu(settings):
    while True:
        print(MENU)
        choice = input("Ваш вибір: ").strip()
        try:
            if choice == "1":
                for path in create_demo_files():
                    print(f"[OK] Створено {path}")
            elif choice == "2":
                process_one(input("Шлях до файлу: ").strip().strip('"'), settings)
            elif choice == "3":
                compare_folder(input("Шлях до папки: ").strip().strip('"'), settings)
            elif choice == "4":
                change_settings(settings)
            elif choice == "0":
                print("Роботу завершено.")
                return
            else:
                print("[ПОМИЛКА] Немає такого пункту меню.")
        except (OSError, ValueError, ArithmeticError, RuntimeError) as error:
            print(f"[ПОМИЛКА] {error}")


def main():
    parser = argparse.ArgumentParser(description="Аналіз аудіофайлів")
    parser.add_argument("--file", help="проаналізувати один файл без меню")
    parser.add_argument("--config", default="config.json", help="файл параметрів")
    args = parser.parse_args()
    settings = load_settings(args.config)
    try:
        if args.file:
            process_one(args.file, settings)
        else:
            menu(settings)
    except (KeyboardInterrupt, EOFError):
        print("\nРоботу перервано користувачем.")
    except (OSError, ValueError, ArithmeticError, RuntimeError) as error:
        print(f"[ПОМИЛКА] {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
