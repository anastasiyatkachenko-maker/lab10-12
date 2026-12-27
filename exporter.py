"""Збереження результатів у CSV, JSON та PDF."""
import csv
import json
from pathlib import Path

from matplotlib import font_manager
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table


def save_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
    return Path(path)


def save_json(rows, path):
    Path(path).write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    return Path(path)


def save_pdf(row, images, path):
    """Підсумковий звіт: таблиця показників і графіки."""
    font = font_manager.findfont("DejaVu Sans")   # шрифт із кирилицею
    pdfmetrics.registerFont(TTFont("DejaVu", font))
    styles = getSampleStyleSheet()
    for name in ("Title", "Normal"):
        styles[name].fontName = "DejaVu"
    table = Table([["Показник", "Значення"]] + [[k, str(v)] for k, v in row.items()])
    table.setStyle([("FONTNAME", (0, 0), (-1, -1), "DejaVu"),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey)])
    story = [Paragraph("Звіт про аналіз аудіофайлу", styles["Title"]), table, Spacer(1, 12)]
    for image in images:
        width, height = ImageReader(str(image)).getSize()
        story += [Image(str(image), width=450, height=450 * height / width), Spacer(1, 8)]
    SimpleDocTemplate(str(path)).build(story)
    return Path(path)
