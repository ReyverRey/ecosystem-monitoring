"""Схема БД (ER) и UML-диаграмма компонентов для презентации."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"

BLUE = "#2f6db3"
NAVY = "#1f3864"
LIGHT = "#e8f0fa"
ROW = "#f7f9fc"
GRAY = "#5b6570"


def table_box(ax, x, y, w, title, fields, note=""):
    head_h = 0.42
    row_h = 0.30
    h = head_h + row_h * len(fields)
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=1.3, edgecolor=BLUE, facecolor="white",
                                zorder=2))
    ax.add_patch(FancyBboxPatch((x, y + h - head_h), w, head_h,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=1.3, edgecolor=BLUE, facecolor=BLUE,
                                zorder=3))
    ax.text(x + w / 2, y + h - head_h / 2, title, ha="center", va="center",
            fontsize=10.5, color="white", fontweight="bold", zorder=4)
    for i, line in enumerate(fields):
        fy = y + h - head_h - row_h * (i + 0.55)
        ax.text(x + 0.12, fy, line, ha="left", va="center", fontsize=8.8,
                color="#1c2733", zorder=4, family="DejaVu Sans")
        if i % 2 == 1:
            ax.add_patch(Rectangle((x + 0.02, fy - row_h / 2), w - 0.04, row_h,
                                   facecolor=ROW, edgecolor="none", zorder=3))
    if note:
        ax.text(x + w / 2, y - 0.18, note, ha="center", va="top", fontsize=8.0,
                color=GRAY, style="italic")


def arrow(ax, p1, p2, label="", rad=0.0, ls=(0, (4, 3))):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=14,
                                 linewidth=1.4, color=BLUE, linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}", zorder=1))
    if label:
        mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
        ax.text(mx, my, label, ha="center", va="center", fontsize=8.2,
                color=GRAY, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2))


# ---------------- ER-диаграмма ----------------
fig, ax = plt.subplots(figsize=(12.2, 5.6), dpi=200)
ax.set_xlim(0, 12.2)
ax.set_ylim(0, 5.6)
ax.axis("off")

table_box(ax, 0.35, 3.05, 3.4, "users", [
    "username        PK  TEXT",
    "password_hash      TEXT",
    "salt               TEXT",
    "pet_name           TEXT",
    "avatar             TEXT",
    "region             TEXT",
    "created_ts         REAL",
])
table_box(ax, 4.35, 3.35, 3.1, "state", [
    "user           PK/FK  TEXT",
    "xp                    INTEGER",
    "last_feed_ts          REAL",
], note="1 : 1 — состояние питомца")
table_box(ax, 0.35, 0.55, 3.4, "answers", [
    "user            FK  TEXT",
    "question_id         TEXT",
    "ts                  REAL",
    "correct             INTEGER",
], note="1 : N — ответы квиза")
table_box(ax, 4.35, 0.55, 3.4, "guesses", [
    "user            FK  TEXT",
    "year                INTEGER",
    "guess_value         REAL",
    "actual_value        REAL",
    "error_pct           REAL",
    "win                 INTEGER",
], note="1 : N — попытки «угадай год»")

arrow(ax, (3.75, 4.15), (4.35, 4.15), "1 : 1")
arrow(ax, (3.4, 3.05), (5.0, 2.77), rad=-0.1, label="1 : N")
arrow(ax, (2.05, 3.05), (2.05, 2.55))

ax.text(8.05, 4.3, "SQLite, файл app/data.db\nХранится локально,\nбез сервера БД",
        ha="left", va="top", fontsize=10.5, color=NAVY)
ax.text(8.05, 3.05, "users — учётные записи:\nпароль хранится как\nсоль + хеш (PBKDF2).",
        ha="left", va="top", fontsize=9.2, color=GRAY)
ax.text(8.05, 1.95, "state — сытость/опыт,\nanswers — история квиза,\nguesses — история\n«угадай год».",
        ha="left", va="top", fontsize=9.2, color=GRAY)

fig.subplots_adjust(0, 0, 1, 1)
fig.savefig(FIG / "db_schema.png", dpi=200, facecolor="white")
plt.close(fig)

# ---------------- UML: компоненты ----------------
fig, ax = plt.subplots(figsize=(12.2, 5.4), dpi=200)
ax.set_xlim(0, 12.2)
ax.set_ylim(0, 5.4)
ax.axis("off")


def comp(x, y, w, h, title, lines, fc=LIGHT, ec=BLUE):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.03,rounding_size=0.08",
                                linewidth=1.4, edgecolor=ec, facecolor=fc, zorder=2))
    ax.text(x + w / 2, y + h - 0.26, title, ha="center", va="center",
            fontsize=11, color=NAVY, fontweight="bold", zorder=3)
    if lines:
        ax.text(x + w / 2, y + h / 2 - 0.18, "\n".join(lines), ha="center",
                va="center", fontsize=8.8, color="#1c2733", zorder=3)


comp(4.55, 3.55, 3.1, 1.35, "«Интерфейс»", ["app.py — 6 страниц,", "карта, графики, квиз"])
comp(8.35, 3.55, 3.2, 1.35, "«Геймификация»", ["tamagotchi.py — питомец,", "moderation.py — фильтр ввода"])
comp(0.35, 3.55, 3.35, 1.35, "«Конвейер данных»", ["fetch_belstat_api.py,", "parse_belstat_a2 / seis / rtf.py"])
comp(4.55, 0.45, 3.1, 1.25, "«Аналитика»", ["eda_analysis.py, train_forecast.py,", "passport.py"])
comp(8.15, 0.9, 3.4, 0.95, "«Хранилище»", ["SQLite: users, state,", "answers, guesses"])
comp(0.35, 0.55, 3.35, 1.05, "«Данные»", ["tidy-датасеты CSV,", "книги xlsx, отчёт RTF"])

arrow(ax, (6.1, 3.55), (6.1, 1.7), "читает датасеты")
arrow(ax, (7.65, 4.25), (8.35, 4.25), "вызывает")
arrow(ax, (3.7, 4.25), (4.55, 4.25), "данные")
arrow(ax, (9.9, 3.55), (9.9, 1.85), "SQLite")
arrow(ax, (3.7, 1.1), (4.55, 1.1), "читает")
arrow(ax, (2.0, 3.55), (2.0, 1.6), "парсинг")

ax.text(6.1, 0.08, "Стрелки — зависимости между модулями; каждая часть запускается отдельно.",
        ha="center", va="bottom", fontsize=8.8, color=GRAY, style="italic")

fig.subplots_adjust(0, 0, 1, 1)
fig.savefig(FIG / "uml_components.png", dpi=200, facecolor="white")
plt.close(fig)
print("saved: db_schema.png, uml_components.png")
