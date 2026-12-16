"""Презентация к защите курсовой работы «Мониторинг качества воздуха».

15 слайдов, 5–7 минут. У каждого слайда своя композиция: крупный тезис,
плитки с цифрами, чипы источников, тёмная панель, схема, таблица, скриншоты.
Заметки докладчика прилагаются.

Запуск: python docs/build_presentation.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
DST = ROOT / "docs" / "Презентация - Мониторинг экосистемы.pptx"

NAVY = RGBColor(0x1B, 0x31, 0x5B)
ACCENT = RGBColor(0x2F, 0x6D, 0xB3)
SKY = RGBColor(0x6F, 0x9F, 0xD3)
GRAY = RGBColor(0x3E, 0x46, 0x50)
LIGHT = RGBColor(0x6B, 0x74, 0x80)
PANEL = RGBColor(0xEF, 0xF3, 0xF8)
PANEL2 = RGBColor(0xE3, 0xEC, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W = prs.slide_width


def txbox(slide, x, y, w, h, text, size=18, bold=False, color=GRAY,
          align=PP_ALIGN.LEFT, italic=False, spacing=1.0, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, line in enumerate(text.split("\n")):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = align
        par.line_spacing = spacing
        run = par.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        run.font.name = font
    return box


def header(slide, num, title, subtitle=None):
    txbox(slide, 0.75, 0.38, 0.8, 0.3, f"{num:02d}", size=12, bold=True,
          color=ACCENT)
    txbox(slide, 1.15, 0.33, 11.3, 0.72, title, size=29, bold=True, color=NAVY)
    if subtitle:
        txbox(slide, 1.15, 1.08, 11.3, 0.4, subtitle, size=14, color=LIGHT)


def page(slide, n):
    txbox(slide, 12.25, 7.03, 0.8, 0.3, str(n), size=10, color=LIGHT,
          align=PP_ALIGN.RIGHT)


def rect(slide, x, y, w, h, fill=PANEL, line=None, radius=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(1)
    sh.shadow.inherit = False
    if radius:
        try:
            sh.adjustments[0] = 0.12
        except Exception:
            pass
    return sh


def chip(slide, x, y, w, h, text, size=12.5, fill=PANEL, color=GRAY,
         bold=False, align=PP_ALIGN.LEFT, pad=0.16):
    rect(slide, x, y, w, h, fill=fill, radius=True)
    txbox(slide, x + pad, y, w - 2 * pad, h, text, size=size, color=color,
          bold=bold, align=align, spacing=1.0)
    # вертикальное центрирование вручную
    return None


def chip_text(slide, x, y, w, h, text, size=12.5, fill=PANEL, color=GRAY,
              bold=False, align=PP_ALIGN.LEFT, pad=0.16):
    rect(slide, x, y, w, h, fill=fill, radius=True)
    txbox(slide, x + pad, y + h / 2 - 0.19 * (len(text.split("\n"))),
          w - 2 * pad, h, text, size=size, color=color, bold=bold,
          align=align, spacing=1.05)


def image_fit(slide, name, x, y, max_w, max_h):
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(Inches(max_w) / iw, Inches(max_h) / ih)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                    int(iw * scale), int(ih * scale))


def table(slide, x, y, width, rows, ratios, size=11, row_h=0.5, first_mono=True):
    ncols = len(rows[0])
    shape = slide.shapes.add_table(len(rows), ncols, Inches(x), Inches(y),
                                   Inches(width), Inches(row_h * len(rows)))
    tbl = shape.table
    total = sum(ratios)
    for i, ratio in enumerate(ratios):
        tbl.columns[i].width = Emu(int(Inches(width) * ratio / total))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else PANEL
            par = cell.text_frame.paragraphs[0]
            par.alignment = PP_ALIGN.LEFT
            run = par.add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else GRAY
            run.font.name = FONT
    return tbl


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


# ================= 1. Титул =================
s = prs.slides.add_slide(BLANK)
txbox(s, 0.75, 0.55, 8.0, 0.3,
      "МГЭИ им. А.Д. Сахарова · кафедра информационных технологий в экологии "
      "и медицине", size=11, color=LIGHT)
txbox(s, 0.75, 1.35, 8.2, 2.6,
      "СИСТЕМА\nМОНИТОРИНГА ВОЗДУХА\nПО ГОРОДАМ БЕЛАРУСИ",
      size=38, bold=True, color=NAVY, spacing=1.02)
rect(s, 0.78, 4.25, 1.5, 0.05, fill=ACCENT)
txbox(s, 0.75, 4.5, 7.6, 0.4, "Курсовая работа · Минск, 2026", size=15,
      color=ACCENT, bold=True)
txbox(s, 0.75, 5.25, 7.2, 0.9,
      "Гапоник Ангелина Михайловна\n4 курс · группа А31ИТ1", size=15)
txbox(s, 0.75, 6.25, 7.2, 0.8,
      "Научный руководитель: Е.В. Кот,\nст. преподаватель кафедры ИТЭиМ",
      size=12.5, color=LIGHT)
for i, (value, label) in enumerate([("12", "городов в выборке"),
                                    ("21", "год наблюдений"),
                                    ("5", "загрязняющих веществ")]):
    y = 1.55 + i * 1.6
    txbox(s, 10.3, y, 2.3, 0.7, value, size=40, bold=True, color=ACCENT)
    txbox(s, 10.3, y + 0.62, 2.4, 0.5, label, size=11.5, color=LIGHT)
    if i < 2:
        rect(s, 10.3, y + 1.25, 2.2, 0.012, fill=PANEL2)
txbox(s, 10.3, 6.35, 2.4, 0.6, "Белстат · 2005–2025", size=10, color=LIGHT)
notes(s, "Добрый день! Тема работы — «Система мониторинга качества воздуха "
         "по городам Беларуси». Это не только анализ, но и работающая система: "
         "конвейер данных, расчёты и дашборд.")

# ================= 2. Актуальность =================
s = prs.slides.add_slide(BLANK)
header(s, 2, "Почему это важно")
txbox(s, 0.75, 1.55, 11.6, 1.6,
      "Данные о качестве воздуха есть.\nНет инструмента, который превращает "
      "их в понятную картину.", size=26, bold=True, color=NAVY, spacing=1.15)
for i, (value, label) in enumerate([
        ("26", "городов в сети НСМОС"),
        ("87", "пунктов наблюдения"),
        ("21 год", "непрерывных рядов по 12 городам")]):
    x = 0.75 + i * 4.0
    txbox(s, x, 3.65, 3.7, 0.8, value, size=34, bold=True, color=ACCENT)
    txbox(s, x, 4.45, 3.7, 0.7, label, size=13, color=LIGHT)
txbox(s, 0.75, 5.55, 11.6, 1.0,
      "Справочники не дают ни сравнения городов, ни динамики. Эту задачу "
      "решает система: сводит публикации, считает тренды и показывает результат.",
      size=15, color=GRAY)
notes(s, "Данные публикуются справочниками и ежегодниками: сравнить города "
         "и увидеть динамику по ним трудно. Сеть — 26 городов и 87 постов. "
         "Система собирает эти публикации и делает их пригодными для анализа.")

# ================= 3. Объект и предмет =================
s = prs.slides.add_slide(BLANK)
header(s, 3, "Что именно исследуем")
txbox(s, 0.75, 1.6, 5.6, 0.3, "ОБЪЕКТ", size=12, bold=True, color=ACCENT)
txbox(s, 0.75, 1.95, 5.6, 1.7,
      "Воздух городов Беларуси и то, как его состояние фиксирует официальная "
      "статистика.", size=19, color=GRAY, spacing=1.15)
rect(s, 0.78, 3.65, 5.3, 0.012, fill=PANEL2)
txbox(s, 6.95, 1.6, 5.6, 0.3, "ПРЕДМЕТ", size=12, bold=True, color=ACCENT)
txbox(s, 6.95, 1.95, 5.6, 1.7,
      "Путь данных: сбор, очистка, анализ и интерфейс, который делает "
      "их понятными.", size=19, color=GRAY, spacing=1.15)
rect(s, 6.98, 3.65, 5.3, 0.012, fill=PANEL2)
chip_text(s, 0.75, 4.25, 4.7, 0.62,
          "12 городов · 5 веществ · 2005–2025", size=13, fill=PANEL,
          color=NAVY, bold=True)
txbox(s, 0.75, 5.3, 11.6, 0.9,
      "Границы: годовые агрегаты официальной статистики; система "
      "не заменяет оперативные данные Белгидромета.", size=14, color=LIGHT)
notes(s, "Объект — воздух городов и его отражение в статистике. Предмет — "
         "путь данных и программная реализация. Работаем с годовыми данными: "
         "12 городов, пять веществ, 2005–2025.")

# ================= 4. Данные =================
s = prs.slides.add_slide(BLANK)
header(s, 4, "Откуда берём данные", "Пять официальных источников — один формат")
sources = [
    "Белстат A.2 — концентрации по 12 городам",
    "Белстат C.1–C.16, I.1 — вода и отходы",
    "SDMX API — срезы по областям",
    "Минприроды — отчёт по отходам",
    "НСМОС — 26 городов, 87 постов",
]
for i, text in enumerate(sources):
    chip_text(s, 0.75, 1.65 + i * 0.75, 6.9, 0.6, text, size=13)
rect(s, 8.15, 1.65, 4.35, 3.6, fill=NAVY)
for i, (value, label) in enumerate([("6739", "строк по воздуху"),
                                    ("79 %", "значений заполнено"),
                                    ("5", "источников в конвейере")]):
    y = 1.95 + i * 1.1
    txbox(s, 8.45, y, 3.8, 0.55, value, size=28, bold=True, color=WHITE)
    txbox(s, 8.45, y + 0.5, 3.8, 0.4, label, size=11.5, color=SKY)
txbox(s, 0.75, 5.75, 11.6, 0.9,
      "Сложность — в формате: зоны наблюдения, диапазоны вместо чисел, "
      "пропуски. Без отдельного разборщика не обойтись.", size=14, color=LIGHT)
notes(s, "Источники — публикации Белстата, SDMX API и отчёт Минприроды. "
         "Всё сводится к tidy-формату: одна строка — одно измерение. "
         "Получилось 6739 строк по воздуху, заполнено 79 %.")

# ================= 5. Цель и задачи =================
s = prs.slides.add_slide(BLANK)
header(s, 5, "Цель и шаги")
txbox(s, 0.75, 1.6, 4.6, 0.3, "ЦЕЛЬ", size=12, bold=True, color=ACCENT)
txbox(s, 0.75, 1.95, 4.8, 2.9,
      "Свести разрозненные публикации в систему, которая показывает состояние "
      "воздуха и объясняет его.", size=21, color=NAVY, spacing=1.2)
rect(s, 0.78, 4.9, 4.4, 0.012, fill=PANEL2)
txbox(s, 0.75, 5.15, 4.8, 1.0,
      "Результат — работающее приложение,\nа не набор разрозненных графиков.",
      size=13, color=LIGHT)
tasks = [
    "01  Разобраться в нормативах и сервисах",
    "02  Собрать воздух, воду и отходы",
    "03  Привести данные к одному формату",
    "04  Найти тренды и связи",
    "05  Посчитать экопаспорт регионов",
    "06  Сделать дашборд и проверить тестами",
]
for i, t in enumerate(tasks):
    col = i // 3
    row = i % 3
    x = 6.1 + col * 3.55
    y = 2.1 + row * 1.55
    txbox(s, x, y, 3.3, 0.85, t, size=13.5, color=GRAY, spacing=1.1)
notes(s, "Цель — единая система, а не набор графиков. Шесть шагов: изучить "
         "предметную область, собрать и очистить данные, проанализировать, "
         "посчитать экопаспорт, сделать интерфейс и проверить его.")

# ================= 6. Средства и модели =================
s = prs.slides.add_slide(BLANK)
header(s, 6, "Инструменты и расчёты")
txbox(s, 0.75, 1.55, 4.8, 0.3, "СТЕК", size=12, bold=True, color=ACCENT)
stack = [
    "Python · pandas · openpyxl",
    "NumPy · SciPy · Matplotlib",
    "Streamlit · Plotly",
    "SQLite · pytest · git",
]
for i, text in enumerate(stack):
    chip_text(s, 0.75, 1.9 + i * 0.78, 4.7, 0.62, text, size=13)
txbox(s, 0.75, 5.15, 4.8, 0.9,
      "Один язык на всех этапах:\nот разбора файлов до интерфейса.",
      size=12.5, color=LIGHT)
rect(s, 5.95, 1.55, 6.55, 4.45, fill=PANEL)
txbox(s, 6.2, 1.72, 6.0, 0.3, "ФОРМУЛЫ", size=12, bold=True, color=ACCENT)
formulas = [
    ("Тренд — Тейл–Сен", "slope = med (xj − xi)/(j − i)"),
    ("Связь — Пирсон", "r = cov(x, y)/(σx·σy)"),
    ("Шкала — min–max", "s = 100·(x − xmin)/(xmax − xmin)"),
    ("Индекс экопаспорта", "I = Σ wk·sk / Σ wk"),
]
for i, (name, formula) in enumerate(formulas):
    y = 2.15 + i * 0.95
    txbox(s, 6.2, y, 6.0, 0.3, name, size=12, color=LIGHT)
    txbox(s, 6.2, y + 0.3, 6.0, 0.4, formula, size=15, color=NAVY, bold=True)
txbox(s, 0.75, 6.25, 11.6, 0.5,
      "Тейл–Сен устойчив к выбросам; интервалы — бутстрэп по каждой серии.",
      size=12.5, color=LIGHT, italic=True)
notes(s, "Стек — Python, pandas, SciPy, Streamlit и SQLite. Считаем наклон "
         "Тейла–Сена, корреляцию Пирсона, min-max шкалу и взвешенный индекс. "
         "Формулы (1)–(3) — в главе 2 записки.")

# ================= 7. Схема БД =================
s = prs.slides.add_slide(BLANK)
header(s, 7, "Где хранится состояние", "SQLite · четыре таблицы · без сервера")
image_fit(s, "db_schema.png", 0.55, 1.6, 8.9, 5.1)
tables = [
    ("users", "аккаунты и профиль"),
    ("state", "сытость и опыт"),
    ("answers", "ответы квиза"),
    ("guesses", "попытки «угадай год»"),
]
for i, (name, desc) in enumerate(tables):
    y = 1.6 + i * 0.92
    txbox(s, 9.35, y, 3.2, 0.3, name, size=13, bold=True, color=ACCENT)
    txbox(s, 9.35, y + 0.28, 3.2, 0.4, desc, size=11.5, color=LIGHT)
txbox(s, 9.35, 5.45, 3.2, 0.8, "Пароль — соль + хеш;\nбаза лежит локально.",
      size=11.5, color=LIGHT)
notes(s, "Состояние пользователей и игры хранится в SQLite: users, state, "
         "answers и guesses. Пароли — соль и хеш, база локальная, сервер не нужен.")

# ================= 8. Ключевые процедуры =================
s = prs.slides.add_slide(BLANK)
header(s, 8, "Что делает код", "Семь модулей — от ячейки Excel до страницы дашборда")
rows = [
    ["Модуль", "Функции", "Задача"],
    ["parse_belstat_a2.py", "parse_cell()", "ячейка → число, зона, диапазон"],
    ["parse_belstat_seis.py", "parse_sheet()", "листы воды и отходов"],
    ["fetch_belstat_api.py", "api_post(), decode()", "запрос SDMX и разбор ответа"],
    ["eda_analysis.py", "theilslopes()", "наклон тренда и интервал"],
    ["passport.py", "norm_score(), build()", "шкала 0–100 и экопаспорт"],
    ["tamagotchi.py", "register_user()", "аккаунт, питомец, «угадай год»"],
    ["moderation.py", "check_registration()", "фильтр нецензурных слов"],
]
table(s, 0.75, 1.55, 11.85, rows, [3.0, 4.1, 4.8], size=11, row_h=0.56)
txbox(s, 0.75, 6.3, 11.6, 0.4,
      "Модули проверяются юнит-тестами, страницы — smoke-тестом.", size=12.5,
      color=LIGHT, italic=True)
notes(s, "Ключевые функции: разбор ячеек, листов и SDMX, оценка трендов, "
         "экопаспорт, регистрация с проверкой ввода. Всё покрыто тестами.")

# ================= 9. UML =================
s = prs.slides.add_slide(BLANK)
header(s, 9, "Как устроена система")
image_fit(s, "uml_components.png", 0.55, 1.5, 8.5, 4.9)
points = [
    ("Конвейер", "собирает и чистит данные"),
    ("Аналитика", "считает тренды и паспорт"),
    ("Интерфейс", "показывает, игра вовлекает"),
]
for i, (name, desc) in enumerate(points):
    y = 1.7 + i * 1.25
    txbox(s, 9.3, y, 3.3, 0.3, name, size=13, bold=True, color=ACCENT)
    txbox(s, 9.3, y + 0.3, 3.3, 0.6, desc, size=11.5, color=LIGHT)
txbox(s, 9.3, 5.55, 3.3, 0.9, "Связь — CSV и SQLite:\nконвейер заменяется отдельно.",
      size=11.5, color=LIGHT)
notes(s, "Система разделена на компоненты: конвейер, аналитика, интерфейс, "
         "геймификация и хранилище. Слабая связность позволяет заменить "
         "конвейер, не трогая интерфейс.")

# ================= 10. Интерфейс =================
s = prs.slides.add_slide(BLANK)
header(s, 10, "Что видит пользователь")
rect(s, 0.7, 1.55, 6.25, 4.75, fill=PANEL)
image_fit(s, "app_obzor.png", 0.85, 1.68, 5.95, 4.5)
rect(s, 7.15, 1.95, 5.5, 4.35, fill=PANEL)
image_fit(s, "app_dinamika.png", 7.3, 2.08, 5.2, 4.1)
txbox(s, 0.85, 6.4, 6.0, 0.3, "Карта: концентрация за выбранный год", size=11.5,
      color=LIGHT)
txbox(s, 7.3, 6.4, 5.2, 0.3, "Динамика: ряды и рейтинг городов", size=11.5,
      color=LIGHT)
notes(s, "На карте города окрашены по концентрации за год, на соседней "
         "странице — графики динамики и рейтинг. Всё работает локально.")

# ================= 11. Экопаспорт =================
s = prs.slides.add_slide(BLANK)
header(s, 11, "Экопаспорт региона")
image_fit(s, "app_ekopasport.png", 5.0, 1.5, 7.6, 5.1)
items = [
    ("01", "Профиль региона —\nлепестковая диаграмма"),
    ("02", "Веса блоков:\nвоздух, вода, отходы"),
    ("03", "Сценарий «что если»\nи выгрузка карточки"),
]
for i, (num, text) in enumerate(items):
    y = 1.7 + i * 1.5
    txbox(s, 0.75, y, 0.7, 0.4, num, size=18, bold=True, color=ACCENT)
    txbox(s, 1.5, y - 0.03, 3.2, 0.95, text, size=14, color=GRAY, spacing=1.1)
notes(s, "Экопаспорт — профиль региона, настраиваемые веса и сценарий "
         "«что если». Карточку можно скачать в PNG.")

# ================= 12. Геймификация =================
s = prs.slides.add_slide(BLANK)
header(s, 12, "Учиться играя")
for i, (value, label) in enumerate([("48", "вопросов\nв четырёх категориях"),
                                    ("10 %", "порог победы\nв «угадай год»"),
                                    ("6", "страниц\nв дашборде")]):
    x = 0.9 + i * 4.0
    oval = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(1.6),
                              Inches(1.55), Inches(1.55))
    oval.fill.solid()
    oval.fill.fore_color.rgb = PANEL
    oval.line.fill.background()
    oval.shadow.inherit = False
    txbox(s, x, 2.08, 1.55, 0.6, value, size=24, bold=True, color=ACCENT,
          align=PP_ALIGN.CENTER)
    txbox(s, x + 1.85, 1.9, 2.0, 0.9, label, size=12.5, color=LIGHT,
          spacing=1.1)
txbox(s, 0.75, 3.85, 11.6, 1.0,
      "Питомец-хранитель: сытость растёт за верные ответы, здоровье зависит "
      "от индекса региона.", size=16, color=GRAY)
txbox(s, 0.75, 5.0, 11.6, 0.7,
      "Награда — раз в сутки; прогресс хранится в SQLite и не теряется "
      "при перезапуске.", size=14, color=LIGHT)
notes(s, "Игровой модуль: 48 вопросов, режим «угадай год» с порогом 10 % "
         "и питомец, чьё состояние зависит от региона. Награда — раз в сутки.")

# ================= 13. Результаты CO =================
s = prs.slides.add_slide(BLANK)
header(s, 13, "Что показали данные")
image_fit(s, "air_CO_by_city.png", 5.1, 1.5, 7.5, 4.9)
tiles = [
    ("8 из 12", "городов со снижением CO"),
    ("−44,9", "мкг/м³ в год — Полоцк"),
    ("+43,5", "Пинск: единственный сильный рост"),
]
for i, (value, label) in enumerate(tiles):
    y = 1.65 + i * 1.45
    txbox(s, 0.75, y, 3.9, 0.6, value, size=26, bold=True, color=ACCENT)
    txbox(s, 0.75, y + 0.5, 3.9, 0.5, label, size=11.5, color=LIGHT)
txbox(s, 0.75, 6.0, 11.6, 0.4,
      "NO₂: снижение в трёх городах, рост — в Орше.", size=12.5, color=LIGHT,
      italic=True)
notes(s, "CO снижается в восьми городах из двенадцати. Сильнее всего — Полоцк "
         "и Могилёв, а растёт в Пинске и Гомеле. По NO₂ минус в трёх городах, "
         "плюс — в Орше.")

# ================= 14. Итоги =================
s = prs.slides.add_slide(BLANK)
header(s, 14, "Итоги")
done = [
    "Единый набор данных из пяти источников",
    "Тренды, корреляции, аномалия 2020 года",
    "Экопаспорт с настраиваемыми весами",
    "Дашборд: шесть страниц и игра",
    "Код, данные и сборка — в git",
]
for i, text in enumerate(done):
    y = 1.6 + i * 0.72
    rect(s, 0.79, y + 0.12, 0.16, 0.16, fill=ACCENT)
    txbox(s, 1.15, y, 6.7, 0.5, text, size=15, color=GRAY)
rect(s, 8.35, 1.55, 4.2, 3.1, fill=PANEL)
txbox(s, 8.6, 1.72, 3.7, 0.3, "ПРОВЕРЕНО", size=12, bold=True, color=ACCENT)
checks = ["юнит-тесты модулей", "smoke-тест страниц",
          "контрольные суммы", "ручная проверка интерфейса"]
for i, text in enumerate(checks):
    txbox(s, 8.6, 2.15 + i * 0.55, 3.7, 0.4, "— " + text, size=12.5, color=GRAY)
rect(s, 0.75, 5.55, 11.8, 0.95, fill=NAVY)
txbox(s, 1.0, 5.72, 11.3, 0.7,
      "Цель достигнута. Дальше — данные Белгидромета, PM2.5 и метеофакторы.",
      size=14, color=WHITE)
notes(s, "Итог: данные собраны и очищены, анализ выполнен, экопаспорт и дашборд "
         "готовы, всё проверено. В дипломе — оперативные данные Белгидромета, "
         "PM2.5 и метеофакторы.")

# ================= 15. Спасибо =================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 3.2, 13.333, 0.06, fill=ACCENT)
txbox(s, 0.75, 2.15, 11.8, 0.9, "Спасибо за внимание", size=40, bold=True,
      color=NAVY, align=PP_ALIGN.CENTER)
txbox(s, 0.75, 3.5, 11.8, 0.5, "Вопросы приветствуются", size=18,
      color=LIGHT, align=PP_ALIGN.CENTER)
txbox(s, 0.75, 4.4, 11.8, 0.6,
      "Гапоник Ангелина Михайловна · группа А31ИТ1 · МГЭИ им. А.Д. Сахарова",
      size=12.5, color=LIGHT, align=PP_ALIGN.CENTER)
notes(s, "Спасибо за внимание! Готова ответить на вопросы.")

DST.parent.mkdir(parents=True, exist_ok=True)
prs.save(DST)
print(f"saved: {DST}")
print(f"slides: {len(prs.slides)}")
