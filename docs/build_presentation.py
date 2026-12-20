"""Презентация к защите курсовой работы «Мониторинг качества воздуха».

Стилистика: тёмный индиго + пыльная сирень, тёплый белый фон, скруглённые
карточки, волнистые шапки, круги-бейджи и органические пятна в углах.
15 слайдов, 5–7 минут, заметки докладчика.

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

INK = RGBColor(0x47, 0x4F, 0x70)
INK_D = RGBColor(0x33, 0x3A, 0x5A)
LILAC = RGBColor(0xE3, 0xD5, 0xE5)
LILAC2 = RGBColor(0xEF, 0xE6, 0xF1)
WARM = RGBColor(0xFC, 0xFB, 0xF6)
GRAY = RGBColor(0x55, 0x5A, 0x70)
MUTED = RGBColor(0x86, 0x8B, 0xA1)
PALE = RGBColor(0xD9, 0xCC, 0xE0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Segoe UI"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]
W = 13.333


def txbox(slide, x, y, w, h, text, size=16, bold=False, color=GRAY,
          align=PP_ALIGN.LEFT, italic=False, spacing=1.0):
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
        run.font.name = FONT
    return box


def shape(slide, kind, x, y, w, h, fill, radius=None):
    sh = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    sh.shadow.inherit = False
    if radius is not None:
        try:
            sh.adjustments[0] = radius
        except Exception:
            pass
    return sh


def card(slide, x, y, w, h, fill=LILAC, radius=0.07):
    return shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h, fill, radius)


def blob(slide, x, y, d, fill=LILAC2):
    return shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill)


def dot(slide, x, y, d=0.11, fill=INK):
    return shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill)


def badge(slide, x, y, d, text, size=15.5, fill=INK, color=WHITE):
    shape(slide, MSO_SHAPE.OVAL, x, y, d, d, fill)
    txbox(slide, x, y + d / 2 - (size * 1.33 / 72) / 2, d, 0.5, text, size=size, bold=True,
          color=color, align=PP_ALIGN.CENTER)


def new_slide():
    s = prs.slides.add_slide(BLANK)
    shape(s, MSO_SHAPE.RECTANGLE, 0, 0, W, 7.5, WARM)
    return s


def wave(slide, title):
    sh = shape(slide, MSO_SHAPE.WAVE, -0.15, -0.52, W + 0.3, 1.95, INK)
    try:
        sh.adjustments[0] = 0.22
        sh.adjustments[1] = 0.0
    except Exception:
        pass
    txbox(slide, 0.85, 0.22, 11.6, 0.7, title.upper(), size=25, bold=True,
          color=WHITE)
    return sh


def plain(slide, num, title, subtitle=None):
    badge(slide, 0.62, 0.42, 0.62, str(num), size=16.5)
    txbox(slide, 1.42, 0.38, 11.2, 0.7, title.upper(), size=25, bold=True,
          color=INK)
    if subtitle:
        txbox(slide, 1.44, 1.08, 11.0, 0.4, subtitle, size=14.5, color=MUTED)


def image_fit(slide, name, x, y, max_w, max_h):
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(Inches(max_w) / iw, Inches(max_h) / ih)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y),
                                    int(iw * scale), int(ih * scale))


def table(slide, x, y, width, rows, ratios, size=12, row_h=0.52):
    ncols = len(rows[0])
    shp = slide.shapes.add_table(len(rows), ncols, Inches(x), Inches(y),
                                 Inches(width), Inches(row_h * len(rows)))
    tbl = shp.table
    total = sum(ratios)
    for i, ratio in enumerate(ratios):
        tbl.columns[i].width = Emu(int(Inches(width) * ratio / total))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.09)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = INK
            else:
                cell.fill.fore_color.rgb = WHITE if r % 2 else LILAC2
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
s = new_slide()
blob(s, -3.3, 5.9, 4.3, LILAC2)
blob(s, 12.0, -2.0, 3.8, LILAC)
txbox(s, 0.9, 1.05, 8.6, 2.7,
      "СИСТЕМА\nМОНИТОРИНГА ВОЗДУХА\nПО ГОРОДАМ БЕЛАРУСИ",
      size=40, bold=True, color=INK, spacing=1.02)
pill = card(s, 0.92, 4.05, 2.95, 0.56, LILAC, 0.5)
txbox(s, 0.92, 4.17, 2.95, 0.4, "КУРСОВАЯ РАБОТА", size=14.5, bold=True,
      color=INK, align=PP_ALIGN.CENTER)
txbox(s, 0.9, 5.0, 7.4, 0.9, "Гапоник Ангелина Михайловна\n4 курс · группа А31ИТ1",
      size=16.5, color=GRAY)
txbox(s, 0.9, 6.15, 7.4, 0.8,
      "Научный руководитель: Е.В. Кот,\nст. преподаватель кафедры ИТЭиМ",
      size=13.5, color=MUTED)
for i, (value, label) in enumerate([("12", "городов в выборке"),
                                    ("21", "год наблюдений"),
                                    ("5", "загрязняющих веществ")]):
    y = 1.5 + i * 1.75
    badge(s, 10.35, y, 0.95, value, size=24)
    txbox(s, 10.35, y + 1.02, 2.6, 0.4, label, size=13.5, color=GRAY)
notes(s, "Добрый день! Тема работы — «Система мониторинга качества воздуха "
         "по городам Беларуси». Это не только анализ, но и работающая система: "
         "конвейер данных, расчёты и дашборд.")

# ================= 2. Актуальность =================
s = new_slide()
blob(s, 11.9, 5.9, 3.2, LILAC2)
wave(s, "Актуальность")
txbox(s, 0.85, 1.8, 11.6, 1.5,
      "Данные о качестве воздуха есть.\nНет инструмента, который превращает "
      "их в понятную картину.", size=25, bold=True, color=INK, spacing=1.15)
for i, (value, label) in enumerate([
        ("26", "городов в сети НСМОС"),
        ("87", "пунктов наблюдения"),
        ("21", "год непрерывных рядов")]):
    x = 0.85 + i * 4.0
    card(s, x, 3.65, 3.65, 1.55, LILAC)
    txbox(s, x + 0.3, 3.8, 3.1, 0.7, value, size=32, bold=True, color=INK)
    txbox(s, x + 0.3, 4.55, 3.1, 0.5, label, size=13.5, color=GRAY)
txbox(s, 0.85, 5.75, 11.4, 0.9,
      "Справочники не дают ни сравнения городов, ни динамики. Система сводит "
      "публикации, считает тренды и показывает результат.", size=15.5, color=GRAY)
notes(s, "Данные публикуются справочниками и ежегодниками: сравнить города "
         "и увидеть динамику по ним трудно. Сеть — 26 городов и 87 постов. "
         "Система собирает эти публикации и делает их пригодными для анализа.")

# ================= 3. Объект и предмет =================
s = new_slide()
blob(s, -1.5, 5.3, 3.6, LILAC2)
plain(s, 3, "Объект и предмет исследования")
card(s, 0.85, 1.75, 5.65, 2.45, LILAC)
txbox(s, 1.15, 1.95, 5.0, 0.3, "ОБЪЕКТ", size=13.5, bold=True, color=INK)
txbox(s, 1.15, 2.35, 5.05, 1.7,
      "Воздух городов Беларуси и то, как его состояние фиксирует официальная "
      "статистика.", size=17, color=GRAY, spacing=1.15)
card(s, 6.85, 1.75, 5.65, 2.45, LILAC)
txbox(s, 7.15, 1.95, 5.0, 0.3, "ПРЕДМЕТ", size=13.5, bold=True, color=INK)
txbox(s, 7.15, 2.35, 5.05, 1.7,
      "Путь данных: сбор, очистка, анализ и интерфейс, который делает "
      "их понятными.", size=17, color=GRAY, spacing=1.15)
card(s, 0.85, 4.55, 4.85, 0.58, INK, 0.5)
txbox(s, 0.85, 4.68, 4.85, 0.35, "12 городов · 5 веществ · 2005–2025",
      size=14.5, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
txbox(s, 0.85, 5.55, 11.4, 0.9,
      "Границы: годовые агрегаты официальной статистики; система не заменяет "
      "оперативные данные Белгидромета.", size=15.5, color=MUTED)
notes(s, "Объект — воздух городов и его отражение в статистике. Предмет — "
         "путь данных и программная реализация. Работаем с годовыми данными: "
         "12 городов, пять веществ, 2005–2025.")

# ================= 4. Данные =================
s = new_slide()
blob(s, 11.4, -1.3, 3.0, LILAC2)
wave(s, "Откуда данные")
txbox(s, 0.85, 1.45, 11.0, 0.4, "Пять официальных источников — один формат",
      size=14.5, color=MUTED)
sources = [
    "Белстат A.2 — концентрации по 12 городам",
    "Белстат C.1–C.16, I.1 — вода и отходы",
    "SDMX API — срезы по областям",
    "Минприроды — отчёт по отходам",
    "НСМОС — 26 городов, 87 постов",
]
for i, text in enumerate(sources):
    y = 1.95 + i * 0.78
    card(s, 0.85, y, 6.7, 0.62, LILAC2, 0.5)
    dot(s, 1.1, y + 0.26, 0.1)
    txbox(s, 1.35, y + 0.13, 6.0, 0.4, text, size=14.5, color=GRAY)
card(s, 7.95, 1.9, 4.5, 3.65, INK)
for i, (value, label) in enumerate([("6739", "строк по воздуху"),
                                    ("79 %", "значений заполнено"),
                                    ("5", "источников в конвейере")]):
    y = 2.15 + i * 1.1
    txbox(s, 8.3, y, 3.8, 0.55, value, size=28, bold=True, color=WHITE)
    txbox(s, 8.3, y + 0.52, 3.8, 0.4, label, size=13, color=PALE)
txbox(s, 0.85, 5.95, 11.4, 0.8,
      "Сложность — в формате: зоны наблюдения, диапазоны вместо чисел, "
      "пропуски. Без отдельного разборщика не обойтись.", size=14.5, color=MUTED)
notes(s, "Источники — публикации Белстата, SDMX API и отчёт Минприроды. "
         "Всё сводится к tidy-формату: одна строка — одно измерение. "
         "Получилось 6739 строк по воздуху, заполнено 79 %.")

# ================= 5. Цель и шаги =================
s = new_slide()
blob(s, -1.6, 5.2, 3.8, LILAC2)
plain(s, 5, "Цель и шаги")
txbox(s, 0.85, 1.6, 4.4, 0.3, "ЦЕЛЬ", size=12.5, bold=True, color=MUTED)
txbox(s, 0.85, 2.0, 4.9, 2.6,
      "Свести разрозненные публикации в систему, которая показывает состояние "
      "воздуха и объясняет его.", size=20, color=INK, spacing=1.2)
shape(s, MSO_SHAPE.RECTANGLE, 0.87, 4.75, 4.3, 0.02, PALE)
txbox(s, 0.85, 5.05, 4.9, 0.9,
      "Результат — работающее приложение,\nа не набор разрозненных графиков.",
      size=14, color=MUTED)
tasks = [
    "Разобраться в нормативах и сервисах",
    "Собрать воздух, воду и отходы",
    "Привести данные к одному формату",
    "Найти тренды и связи",
    "Посчитать экопаспорт регионов",
    "Сделать дашборд и проверить тестами",
]
for i, t in enumerate(tasks):
    col = i // 3
    row = i % 3
    x = 6.1 + col * 3.55
    y = 1.95 + row * 1.55
    badge(s, x, y, 0.5, str(i + 1), size=13.5)
    txbox(s, x + 0.7, y + 0.02, 2.65, 0.85, t, size=14.5, color=GRAY, spacing=1.1)
notes(s, "Цель — единая система, а не набор графиков. Шесть шагов: изучить "
         "предметную область, собрать и очистить данные, проанализировать, "
         "посчитать экопаспорт, сделать интерфейс и проверить его.")

# ================= 6. Средства и модели =================
s = new_slide()
blob(s, 12.0, 5.9, 3.0, LILAC2)
wave(s, "Инструменты и модели")
txbox(s, 0.85, 1.45, 4.8, 0.3, "СТЕК", size=12.5, bold=True, color=MUTED)
stack = [
    "Python · pandas · openpyxl",
    "NumPy · SciPy · Matplotlib",
    "Streamlit · Plotly",
    "SQLite · pytest · git",
]
for i, text in enumerate(stack):
    y = 1.85 + i * 0.78
    card(s, 0.85, y, 4.6, 0.62, LILAC2, 0.5)
    txbox(s, 1.15, y + 0.13, 4.0, 0.4, text, size=14.5, color=GRAY)
txbox(s, 0.85, 5.15, 4.7, 0.8,
      "Один язык на всех этапах:\nот разбора файлов до интерфейса.",
      size=13.5, color=MUTED)
card(s, 5.95, 1.75, 6.5, 4.45, LILAC)
txbox(s, 6.25, 1.95, 6.0, 0.3, "ФОРМУЛЫ", size=12.5, bold=True, color=INK)
formulas = [
    ("Тренд — Тейл–Сен", "slope = med (xj − xi)/(j − i)"),
    ("Связь — Пирсон", "r = cov(x, y)/(σx·σy)"),
    ("Шкала — min–max", "s = 100·(x − xmin)/(xmax − xmin)"),
    ("Индекс экопаспорта", "I = Σ wk·sk / Σ wk"),
]
for i, (name, formula) in enumerate(formulas):
    y = 2.4 + i * 0.92
    txbox(s, 6.25, y, 6.0, 0.3, name, size=13, color=GRAY)
    txbox(s, 6.25, y + 0.28, 6.0, 0.4, formula, size=16, color=INK_D, bold=True)
txbox(s, 0.85, 6.45, 11.4, 0.4,
      "Тейл–Сен устойчив к выбросам; интервалы — бутстрэп по каждой серии.",
      size=13.5, color=MUTED, italic=True)
notes(s, "Стек — Python, pandas, SciPy, Streamlit и SQLite. Считаем наклон "
         "Тейла–Сена, корреляцию Пирсона, min-max шкалу и взвешенный индекс. "
         "Формулы (1)–(3) — в главе 2 записки.")

# ================= 7. Схема БД =================
s = new_slide()
blob(s, 12.0, 6.1, 2.8, LILAC2)
plain(s, 7, "Где хранится состояние", "SQLite · четыре таблицы · без сервера")
card(s, 0.55, 1.55, 8.75, 4.95, WHITE)
image_fit(s, "db_schema.png", 0.65, 1.65, 8.55, 4.75)
tables = [
    ("users", "аккаунты и профиль"),
    ("state", "сытость и опыт"),
    ("answers", "ответы квиза"),
    ("guesses", "попытки «угадай год»"),
]
for i, (name, desc) in enumerate(tables):
    y = 1.75 + i * 0.95
    dot(s, 9.65, y + 0.08, 0.11)
    txbox(s, 9.9, y, 3.0, 0.3, name, size=14.5, bold=True, color=INK)
    txbox(s, 9.9, y + 0.3, 3.0, 0.4, desc, size=12.5, color=MUTED)
txbox(s, 9.65, 5.75, 3.2, 0.8, "Пароль — соль + хеш;\nбаза лежит локально.",
      size=12.5, color=MUTED)
notes(s, "Состояние пользователей и игры хранится в SQLite: users, state, "
         "answers и guesses. Пароли — соль и хеш, база локальная, сервер не нужен.")

# ================= 8. Ключевые процедуры =================
s = new_slide()
wave(s, "Что делает код")
txbox(s, 0.85, 1.5, 11.0, 0.4,
      "Семь модулей — от ячейки Excel до страницы дашборда", size=14.5, color=MUTED)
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
table(s, 0.85, 2.0, 11.6, rows, [3.0, 4.1, 4.8], size=12, row_h=0.58)
txbox(s, 0.85, 6.4, 11.4, 0.4,
      "Модули проверяются юнит-тестами, страницы — smoke-тестом.", size=13.5,
      color=MUTED, italic=True)
notes(s, "Ключевые функции: разбор ячеек, листов и SDMX, оценка трендов, "
         "экопаспорт, регистрация с проверкой ввода. Всё покрыто тестами.")

# ================= 9. UML =================
s = new_slide()
blob(s, -1.5, 5.4, 3.4, LILAC2)
plain(s, 9, "Как устроена система")
card(s, 0.55, 1.55, 8.4, 4.9, WHITE)
image_fit(s, "uml_components.png", 0.65, 1.65, 8.2, 4.7)
points = [
    ("Конвейер", "собирает и чистит данные"),
    ("Аналитика", "считает тренды и паспорт"),
    ("Интерфейс", "показывает, игра вовлекает"),
]
for i, (name, desc) in enumerate(points):
    y = 1.75 + i * 1.25
    dot(s, 9.35, y + 0.1, 0.11)
    txbox(s, 9.6, y, 3.3, 0.3, name, size=14.5, bold=True, color=INK)
    txbox(s, 9.6, y + 0.3, 3.3, 0.6, desc, size=12.5, color=MUTED)
txbox(s, 9.35, 5.7, 3.4, 0.9, "Связь — CSV и SQLite:\nконвейер заменяется отдельно.",
      size=12.5, color=MUTED)
notes(s, "Система разделена на компоненты: конвейер, аналитика, интерфейс, "
         "геймификация и хранилище. Слабая связность позволяет заменить "
         "конвейер, не трогая интерфейс.")

# ================= 10. Интерфейс =================
s = new_slide()
blob(s, 11.6, 5.8, 3.2, LILAC2)
wave(s, "Что видит пользователь")
card(s, 0.75, 1.65, 6.0, 4.5, LILAC2)
image_fit(s, "app_obzor.png", 0.9, 1.78, 5.7, 4.25)
card(s, 6.95, 1.65, 5.7, 4.5, LILAC2)
image_fit(s, "app_dinamika.png", 7.1, 1.78, 5.4, 4.25)
txbox(s, 0.9, 6.35, 6.0, 0.3, "Карта: концентрация за выбранный год", size=12.5,
      color=MUTED)
txbox(s, 7.25, 6.35, 5.2, 0.3, "Динамика: сравнение городов за период", size=12.5,
      color=MUTED)
notes(s, "На карте города окрашены по концентрации за год, на соседней "
         "странице — графики динамики и рейтинг. Всё работает локально.")

# ================= 11. Экопаспорт =================
s = new_slide()
blob(s, -1.6, 5.1, 3.6, LILAC2)
plain(s, 11, "Экопаспорт региона")
items = [
    ("1", "Профиль региона —\nлепестковая диаграмма"),
    ("2", "Веса блоков:\nвоздух, вода, отходы"),
    ("3", "Сценарий «что если»\nи выгрузка карточки"),
]
for i, (num, text) in enumerate(items):
    y = 1.8 + i * 1.55
    badge(s, 0.85, y, 0.52, num, size=14.5)
    txbox(s, 1.55, y + 0.02, 3.3, 0.95, text, size=15, color=GRAY, spacing=1.1)
card(s, 5.15, 1.55, 7.45, 4.95, LILAC2)
image_fit(s, "app_ekopasport.png", 5.3, 1.68, 7.15, 4.7)
notes(s, "Экопаспорт — профиль региона, настраиваемые веса и сценарий "
         "«что если». Карточку можно скачать в PNG.")

# ================= 12. Геймификация =================
s = new_slide()
blob(s, 11.9, -1.4, 3.2, LILAC2)
wave(s, "Учиться играя")
for i, (value, label) in enumerate([("48", "вопросов\nв четырёх категориях"),
                                    ("10 %", "порог победы\nв «угадай год»"),
                                    ("6", "страниц\nв дашборде")]):
    x = 0.9 + i * 4.0
    badge(s, x, 1.9, 1.5, value, size=24)
    txbox(s, x + 1.75, 2.2, 2.1, 0.9, label, size=13.5, color=GRAY, spacing=1.15)
txbox(s, 0.85, 4.05, 11.5, 0.9,
      "Питомец-хранитель: сытость растёт за верные ответы, здоровье зависит "
      "от индекса региона.", size=16, color=INK, spacing=1.15)
txbox(s, 0.85, 5.2, 11.5, 0.7,
      "Награда — раз в сутки; прогресс хранится в SQLite и не теряется "
      "при перезапуске.", size=14.5, color=MUTED)
notes(s, "Игровой модуль: 48 вопросов, режим «угадай год» с порогом 10 % "
         "и питомец, чьё состояние зависит от региона. Награда — раз в сутки.")

# ================= 13. Результаты CO =================
s = new_slide()
blob(s, -1.5, 5.3, 3.4, LILAC2)
plain(s, 13, "Что показали данные")
tiles = [
    ("8 из 12", "городов со снижением CO"),
    ("−44,9", "мкг/м³ в год — Полоцк"),
    ("+43,5", "Пинск: сильный рост"),
]
for i, (value, label) in enumerate(tiles):
    y = 1.7 + i * 1.5
    txbox(s, 0.85, y, 4.0, 0.6, value, size=26, bold=True, color=INK)
    txbox(s, 0.85, y + 0.5, 4.0, 0.5, label, size=13, color=MUTED)
txbox(s, 0.85, 6.2, 11.4, 0.4,
      "NO₂: снижение в трёх городах, рост — в Орше.", size=13.5, color=MUTED,
      italic=True)
card(s, 4.95, 1.55, 7.6, 4.95, WHITE)
image_fit(s, "air_CO_by_city.png", 5.05, 1.65, 7.4, 4.75)
notes(s, "CO снижается в восьми городах из двенадцати. Сильнее всего — Полоцк "
         "и Могилёв, а растёт в Пинске и Гомеле. По NO₂ минус в трёх городах, "
         "плюс — в Орше.")

# ================= 14. Итоги =================
s = new_slide()
blob(s, 12.0, 5.7, 3.0, LILAC2)
wave(s, "Итоги")
done = [
    "Единый набор данных из пяти источников",
    "Тренды, корреляции, аномалия 2020 года",
    "Экопаспорт с настраиваемыми весами",
    "Дашборд: шесть страниц и игра",
    "Код, данные и сборка — в git",
]
for i, text in enumerate(done):
    y = 1.75 + i * 0.72
    dot(s, 0.95, y + 0.1, 0.13)
    txbox(s, 1.3, y, 6.7, 0.5, text, size=15.5, color=GRAY)
card(s, 8.35, 1.65, 4.2, 3.0, LILAC)
txbox(s, 8.65, 1.85, 3.7, 0.3, "ПРОВЕРЕНО", size=12.5, bold=True, color=INK)
checks = ["юнит-тесты модулей", "smoke-тест страниц",
          "контрольные суммы", "ручная проверка интерфейса"]
for i, text in enumerate(checks):
    txbox(s, 8.65, 2.3 + i * 0.55, 3.7, 0.4, "— " + text, size=13.5, color=GRAY)
card(s, 0.85, 5.45, 11.6, 0.9, INK, 0.25)
txbox(s, 1.15, 5.68, 11.0, 0.5,
      "Цель достигнута. Дальше — данные Белгидромета, PM2.5 и метеофакторы.",
      size=15.5, color=WHITE)
notes(s, "Итог: данные собраны и очищены, анализ выполнен, экопаспорт и дашборд "
         "готовы, всё проверено. В дипломе — оперативные данные Белгидромета, "
         "PM2.5 и метеофакторы.")

# ================= 15. Спасибо =================
s = new_slide()
blob(s, -1.9, -1.9, 4.6, LILAC)
blob(s, 11.2, 4.9, 3.8, LILAC2)
dot(s, 3.2, 5.9, 0.14, LILAC)
dot(s, 10.4, 1.2, 0.1, INK)
txbox(s, 0.75, 2.55, 11.8, 0.9, "СПАСИБО ЗА ВНИМАНИЕ", size=40, bold=True,
      color=INK, align=PP_ALIGN.CENTER)
card(s, 5.0, 3.75, 3.35, 0.55, INK, 0.5)
txbox(s, 5.0, 3.87, 3.35, 0.35, "ВОПРОСЫ ПРИВЕТСТВУЮТСЯ", size=12, bold=True,
      color=WHITE, align=PP_ALIGN.CENTER)
txbox(s, 0.75, 4.75, 11.8, 0.5,
      "Гапоник Ангелина Михайловна · группа А31ИТ1 · МГЭИ им. А.Д. Сахарова",
      size=13.5, color=MUTED, align=PP_ALIGN.CENTER)
notes(s, "Спасибо за внимание! Готова ответить на вопросы.")

DST.parent.mkdir(parents=True, exist_ok=True)
prs.save(DST)
print(f"saved: {DST}")
print(f"slides: {len(prs.slides)}")
