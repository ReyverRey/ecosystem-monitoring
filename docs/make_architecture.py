"""Блок-схема архитектуры системы для пояснительной записки."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "figures" / "architecture.png"

fig, ax = plt.subplots(figsize=(12.5, 4.6))
ax.set_xlim(0, 12.5)
ax.set_ylim(0, 4.6)
ax.axis("off")

BLUE = "#2f6db3"
LIGHT = "#e8f0fa"
GRAY = "#5b6570"
GRAYL = "#eef0f2"

W, H, Y = 1.82, 1.35, 2.35
GAP = 0.27

labels = [
    "Источники данных\nxlsx Белстата,\nSDMX API, RTF",
    "Извлечение\n(сырые данные)",
    "Очистка\nи проверка схемы",
    "Tidy-датасеты\nCSV, поле\nисточника",
    "Аналитика\nи признаки",
    "Дашборд\nStreamlit",
]

x = 0.18
centers = []
for i, text in enumerate(labels):
    fc = GRAYL if i == 0 else LIGHT
    ec = GRAY if i == 0 else BLUE
    ax.add_patch(FancyBboxPatch((x, Y), W, H,
                                boxstyle="round,pad=0.03,rounding_size=0.07",
                                linewidth=1.4, edgecolor=ec, facecolor=fc))
    ax.text(x + W / 2, Y + H / 2, text, ha="center", va="center",
            fontsize=9.3, color="#1c2733",
            fontweight="bold" if i in (0, 5) else "normal")
    centers.append((x, x + W))
    if i < len(labels) - 1:
        ax.add_patch(FancyArrowPatch((x + W + 0.02, Y + H / 2),
                                     (x + W + GAP - 0.02, Y + H / 2),
                                     arrowstyle="-|>", mutation_scale=15,
                                     linewidth=1.5, color=BLUE))
    x += W + GAP

# тесты и контроль качества
ax.add_patch(FancyBboxPatch((2.6, 0.55), 7.3, 0.85,
                            boxstyle="round,pad=0.03,rounding_size=0.07",
                            linewidth=1.2, edgecolor="#9aa3ab", facecolor="#f7f7f7",
                            linestyle="--"))
ax.text(6.25, 0.97, "Тесты (юнит и smoke), контроль качества данных,\n"
                    "проверка контрольных сумм",
        ha="center", va="center", fontsize=9.3, color="#3d4650")

for cx in (centers[2][0] + W / 2, centers[3][0] + W / 2):
    ax.add_patch(FancyArrowPatch((cx, Y - 0.03), (6.25, 1.45),
                                 arrowstyle="-", mutation_scale=12,
                                 linewidth=1.1, color="#9aa3ab", linestyle="--"))

# подписи этапов
ax.text(0.18, 4.2, "Сбор, хранение и обработка данных", fontsize=9.5, color=GRAY)
ax.text(10.0, 4.2, "Представление", fontsize=9.5, color=GRAY)
ax.text(0.18, 0.15, "Сквозной контроль качества на всех этапах", fontsize=9, color="#7a838c")

fig.tight_layout()
fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor="white")
print("saved:", OUT)
