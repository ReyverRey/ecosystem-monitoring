"""Презентация к защите курсовой работы «Мониторинг качества воздуха».

Структура: титул → актуальность → объект/предмет → предметная область →
цель и задачи → средства и матмодели → схема БД → ключевые процедуры →
UML-диаграмма → интерфейс → геймификация → результаты → заключение →
спасибо за внимание. 15 слайдов, доклад 5–7 минут, заметки докладчика.

Запуск: python docs/build_presentation.py
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
DST = ROOT / "docs" / "Презентация - Мониторинг экосистемы.pptx"

NAVY = RGBColor(0x1F, 0x38, 0x64)
ACCENT = RGBColor(0x2F, 0x6D, 0xB3)
GRAY = RGBColor(0x40, 0x40, 0x40)
LIGHT = RGBColor(0x59, 0x63, 0x70)
PANEL = RGBColor(0xEE, 0xF3, 0xF9)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Arial"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

W = prs.slide_width


def txbox(slide, x, y, w, h, text, size=20, bold=False, color=GRAY,
          align=PP_ALIGN.LEFT, italic=False, font=FONT, spacing=1.0):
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


def bullets(slide, x, y, w, h, items, size=19, space=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, item in enumerate(items):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.space_after = Pt(space)
        par.line_spacing = 1.05
        run = par.add_run()
        run.text = "•  " + item
        run.font.size = Pt(size)
        run.font.color.rgb = GRAY
        run.font.name = FONT
    return box


def header(slide, title, subtitle=None):
    par = slide.shapes.add_textbox(Inches(0.8), Inches(0.42), Inches(11.7), Inches(0.8))
    tf = par.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_top = 0
    run = tf.paragraphs[0].add_run()
    run.text = title
    run.font.size = Pt(28)
    run.font.bold = True
    run.font.color.rgb = NAVY
    run.font.name = FONT
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.22), Inches(2.2), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    line.shadow.inherit = False
    if subtitle:
        txbox(slide, 0.8, 1.34, 11.7, 0.45, subtitle, size=15, color=LIGHT)


def footer(slide, num):
    txbox(slide, 0.8, 7.05, 9.5, 0.3,
          "Мониторинг качества воздуха по городам Беларуси · МГЭИ им. А.Д. Сахарова",
          size=10, color=LIGHT)
    txbox(slide, 11.9, 7.05, 0.8, 0.3, str(num), size=11, color=LIGHT,
          align=PP_ALIGN.RIGHT)


def image_fit(slide, name, x, y, max_w, max_h):
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(Inches(max_w) / iw, Inches(max_h) / ih)
    w, h = int(iw * scale), int(ih * scale)
    return slide.shapes.add_picture(str(path), Inches(x), Inches(y), w, h)


def table(slide, x, y, width, rows, col_ratios, size=12, row_h=0.36):
    ncols = len(rows[0])
    shape = slide.shapes.add_table(len(rows), ncols, Inches(x), Inches(y),
                                   Inches(width), Inches(row_h * len(rows)))
    tbl = shape.table
    total = sum(col_ratios)
    for i, ratio in enumerate(col_ratios):
        tbl.columns[i].width = Emu(int(Inches(width) * ratio / total))
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = tbl.cell(r, c)
            cell.margin_left = Inches(0.06)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT if r == 0 else (
                PANEL if r % 2 == 0 else WHITE)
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


def stat(slide, x, y, w, value, label, h=1.15, value_size=26):
    box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = PANEL
    box.line.fill.background()
    box.shadow.inherit = False
    txbox(slide, x + 0.15, y + 0.10, w - 0.3, 0.5, value, size=value_size,
          bold=True, color=ACCENT)
    txbox(slide, x + 0.15, y + 0.62, w - 0.3, 0.45, label, size=11, color=LIGHT)


def panel(slide, x, y, w, h):
    box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(h))
    box.fill.solid()
    box.fill.fore_color.rgb = PANEL
    box.line.fill.background()
    box.shadow.inherit = False
    return box


# ================= 1. Титул =================
s = prs.slides.add_slide(BLANK)
band = s.shapes.add_shape(1, 0, 0, W, Inches(0.16))
band.fill.solid()
band.fill.fore_color.rgb = ACCENT
band.line.fill.background()
band.shadow.inherit = False
txbox(s, 0.8, 0.5, 11.7, 0.4,
      "МЕЖДУНАРОДНЫЙ ГОСУДАРСТВЕННЫЙ ЭКОЛОГИЧЕСКИЙ ИНСТИТУТ им. А.Д. САХАРОВА",
      size=13, color=LIGHT)
txbox(s, 0.8, 1.0, 11.7, 0.4,
      "Кафедра информационных технологий в экологии и медицине", size=13, color=LIGHT)
txbox(s, 0.8, 2.1, 7.9, 1.9,
      "СИСТЕМА МОНИТОРИНГА\nКАЧЕСТВА ВОЗДУХА\nПО ГОРОДАМ БЕЛАРУСИ",
      size=34, bold=True, color=NAVY, spacing=1.05)
txbox(s, 0.8, 4.3, 7.9, 0.4, "Курсовая работа", size=20, bold=True, color=ACCENT)
txbox(s, 0.8, 5.15, 7.9, 1.0,
      "Выполнила: студентка 4 курса группы А31ИТ1\nГапоник Ангелина Михайловна",
      size=15, color=GRAY)
txbox(s, 0.8, 6.15, 7.9, 0.9,
      "Научный руководитель: ст. преподаватель кафедры ИТЭиМ\nЕ.В. Кот",
      size=13, color=LIGHT)
txbox(s, 0.8, 7.02, 6.0, 0.3, "Минск, 2026", size=13, color=LIGHT)
panel(s, 9.0, 1.85, 3.6, 3.5)
for i, (value, label) in enumerate([("12", "городов с данными"),
                                   ("21", "год наблюдений"),
                                   ("5", "загрязняющих веществ")]):
    y = 2.1 + i * 1.1
    txbox(s, 9.2, y, 3.2, 0.5, value, size=26, bold=True, color=ACCENT)
    txbox(s, 9.2, y + 0.45, 3.2, 0.4, label, size=12, color=LIGHT)
notes(s, "Добрый день! Тема курсовой работы — «Система мониторинга качества "
         "воздуха по городам Беларуси». Работа выполнена на кафедре информационных "
         "технологий в экологии и медицине. Создан работающий программный продукт: "
         "конвейер обработки данных, аналитика и интерактивный дашборд.")

# ================= 2. Актуальность =================
s = prs.slides.add_slide(BLANK)
header(s, "Актуальность")
bullets(s, 0.8, 1.7, 7.4, 4.4, [
    "Качество воздуха определяет здоровье населения, но официальные данные "
    "выходят справочниками и ежегодниками и плохо подходят для сравнения.",
    "Пользователю нужен инструмент, который показывает динамику, сравнивает "
    "города и объясняет обстановку простым языком.",
    "Статистика доступна в машинно-читаемом виде — её можно обрабатывать "
    "автоматически и воспроизводимо.",
], size=18)
stat(s, 8.7, 1.75, 3.9, "26", "городов в сети НСМОС")
stat(s, 8.7, 3.05, 3.9, "87", "стационарных пунктов наблюдения")
stat(s, 8.7, 4.35, 3.9, "21 год", "наблюдений по 12 городам")
footer(s, 2)
notes(s, "Качество воздуха напрямую влияет на здоровье, но официальные данные "
         "публикуются справочниками. Сеть мониторинга — 26 городов и 87 пунктов, "
         "а чтобы сравнить города или увидеть динамику, приходится вручную собирать "
         "таблицы. Работа превращает эти данные в инструмент.")

# ================= 3. Объект и предмет =================
s = prs.slides.add_slide(BLANK)
header(s, "Объект и предмет исследования")
panel(s, 0.8, 1.7, 5.6, 3.2)
txbox(s, 1.05, 1.9, 5.1, 0.4, "Объект", size=22, bold=True, color=ACCENT)
txbox(s, 1.05, 2.4, 5.1, 2.3,
      "Качество атмосферного воздуха в городах Беларуси и его отражение "
      "в официальной статистике наблюдений.", size=17)
panel(s, 6.9, 1.7, 5.6, 3.2)
txbox(s, 7.15, 1.9, 5.1, 0.4, "Предмет", size=22, bold=True, color=ACCENT)
txbox(s, 7.15, 2.4, 5.1, 2.3,
      "Методы сбора, очистки и анализа данных о качестве воздуха, а также "
      "программная реализация системы мониторинга.", size=17)
txbox(s, 0.8, 5.35, 11.7, 0.5,
      "Границы работы: годовые данные 12 городов, 5 загрязняющих веществ, "
      "период 2005–2025 гг.", size=15, color=LIGHT, italic=True)
footer(s, 3)
notes(s, "Объект исследования — качество атмосферного воздуха в городах Беларуси "
         "и его отражение в официальной статистике. Предмет — методы сбора, "
         "очистки и анализа данных, а также программная реализация. Границы: "
         "годовые данные по 12 городам за 2005–2025 годы.")

# ================= 4. Предметная область =================
s = prs.slides.add_slide(BLANK)
header(s, "Предметная область: что и откуда берём",
       "Официальная статистика Белстата, SDMX API и Минприроды")
bullets(s, 0.8, 1.9, 7.6, 4.3, [
    "Государственная сеть НСМОС: 26 городов, 87 стационарных пунктов; "
    "воздух — пять веществ, ПДК среднегодовые.",
    "Белстат A.2 — концентрации CO, NO₂, PM10, SO₂, O₃ по 12 городам "
    "за 2005–2025 гг.",
    "Вода и отходы — публикации C.1–C.16, I.1, SDMX API и отчёт Минприроды "
    "по областям.",
    "Сложности: зоны наблюдения, диапазоны вместо чисел, пропуски — нужен "
    "отдельный разборщик.",
], size=16, space=9)
stat(s, 8.9, 1.9, 3.7, "6739", "строк по воздуху", value_size=24)
stat(s, 8.9, 3.15, 3.7, "79 %", "значений заполнено", value_size=24)
stat(s, 8.9, 4.4, 3.7, "5", "официальных источников", value_size=24)
footer(s, 4)
notes(s, "Источники — открытые публикации Белстата: воздух A.2, вода C.1–C.16, "
         "отходы I.1, SDMX API и отчёт Минприроды. Данные приведены к tidy-формату: "
         "одна строка — одно измерение, у каждого значения сохранён источник. "
         "Получилось 6739 строк по воздуху, заполнено 79 %.")

# ================= 5. Цель и задачи =================
s = prs.slides.add_slide(BLANK)
header(s, "Цель и задачи")
txbox(s, 0.8, 1.55, 11.7, 0.9,
      "Цель — разработать информационную систему мониторинга качества воздуха "
      "по городам Беларуси: конвейер данных, анализ, экопаспорт регионов "
      "и интерактивный дашборд.", size=17)
bullets(s, 0.8, 2.7, 11.7, 3.9, [
    "изучить предметную область, нормативы и существующие системы;",
    "собрать и очистить данные о воздухе, воде и отходах;",
    "выполнить разведочный анализ: динамика, тренды, связи;",
    "рассчитать экопаспорт регионов с настраиваемыми весами;",
    "разработать дашборд с обучающими режимами;",
    "проверить результат тестами и подготовить документацию.",
], size=17, space=9)
footer(s, 5)
notes(s, "Цель — разработать информационную систему мониторинга. Задачи: изучить "
         "предметную область, собрать и очистить данные, выполнить разведочный "
         "анализ, построить экопаспорт регионов и сделать дашборд с обучающими "
         "режимами.")

# ================= 6. Средства и матмодели =================
s = prs.slides.add_slide(BLANK)
header(s, "Средства реализации и математические модели")
rows = [
    ["Слой", "Инструменты"],
    ["Данные", "Python, pandas, openpyxl, SDMX API"],
    ["Анализ", "numpy, scipy, matplotlib, plotly"],
    ["Приложение", "Streamlit, plotly, SQLite"],
    ["Качество", "pytest-тесты, smoke-тест страниц, git"],
]
table(s, 0.8, 1.62, 6.6, rows, [2.3, 4.3], size=12, row_h=0.5)
panel(s, 7.7, 1.62, 4.85, 4.15)
txbox(s, 7.95, 1.78, 4.4, 0.35, "Математические модели", size=15, bold=True, color=NAVY)
txbox(s, 7.95, 2.2, 4.45, 3.4,
      "Тейл–Сен:\nslope = медиана (xj − xi)/(j − i)\n\n"
      "Пирсон:\nr = cov(x, y) / (σx·σy)\n\n"
      "Нормировка:\ns = 100·(x − xmin)/(xmax − xmin)\n\n"
      "Индекс:\nI = Σ wk·sk / Σ wk",
      size=13, color=GRAY, spacing=1.0)
txbox(s, 0.8, 5.95, 11.7, 0.5,
      "Формулы (1)–(3) приведены в главе 2 записки; интервалы трендов — "
      "бутстрэп по сериям «город × вещество».", size=13, color=LIGHT, italic=True)
footer(s, 6)
notes(s, "Стек: Python, pandas, Streamlit, SQLite; расчёты — scipy и numpy. "
         "Основные модели: тренд Тейла–Сена, устойчивый к выбросам; корреляция "
         "Пирсона; min-max нормировка и взвешенный индекс экопаспорта. "
         "Все формулы приведены в записке.")

# ================= 7. Схема БД =================
s = prs.slides.add_slide(BLANK)
header(s, "Схема базы данных", "SQLite: пользователи, состояние питомца, ответы и попытки")
image_fit(s, "db_schema.png", 0.7, 1.72, 11.9, 4.2)
bullets(s, 0.8, 6.2, 11.7, 0.7, [
    "Четыре таблицы, связи 1 : 1 и 1 : N; пароли — соль + хеш, база локальная.",
], size=13)
footer(s, 7)
notes(s, "Для пользователей и игровых режимов есть локальная база SQLite из "
         "четырёх таблиц: users, state, answers и guesses. Пароли хранятся как "
         "соль и хеш, состояние питомца и история ответов — отдельно; сервер БД "
         "не нужен.")

# ================= 8. Ключевые процедуры =================
s = prs.slides.add_slide(BLANK)
header(s, "Ключевые процедуры и функции")
rows = [
    ["Модуль", "Функции", "Назначение"],
    ["parse_belstat_a2.py", "parse_cell()", "разбор ячеек: зоны, диапазоны, пропуски"],
    ["parse_belstat_seis.py", "parse_sheet()", "разбор листов воды и отходов"],
    ["fetch_belstat_api.py", "api_post(), decode()", "запросы SDMX и разбор ответа"],
    ["eda_analysis.py", "theilslopes()", "тренды Тейла–Сена и интервалы"],
    ["passport.py", "norm_score(), build()", "нормировка 0–100 и экопаспорт"],
    ["tamagotchi.py", "register_user()", "регистрация, питомец, «угадай год»"],
    ["moderation.py", "check_registration()", "фильтр недопустимых слов"],
]
table(s, 0.8, 1.55, 11.7, rows, [3.0, 4.2, 5.2], size=11, row_h=0.55)
txbox(s, 0.8, 6.2, 11.7, 0.5,
      "Все модули покрыты юнит-тестами; smoke-тест проходит по всем страницам.",
      size=13, color=LIGHT, italic=True)
footer(s, 8)
notes(s, "Ключевые процедуры: разбор ячеек с зонами и диапазонами, запросы "
         "к SDMX, оценка трендов, расчёт экопаспорта, регистрация с проверкой "
         "ввода и страницы дашборда. Каждая функция покрыта тестами.")

# ================= 9. UML-диаграмма =================
s = prs.slides.add_slide(BLANK)
header(s, "UML-диаграмма компонентов")
image_fit(s, "uml_components.png", 0.7, 1.55, 11.9, 4.6)
bullets(s, 0.8, 6.3, 11.7, 0.6, [
    "Модули слабо связаны: конвейер данных можно заменить, не меняя интерфейс.",
], size=13)
footer(s, 9)
notes(s, "На диаграмме компонентов видно разделение: конвейер данных, аналитика, "
         "интерфейс, геймификация и хранилище. Модули слабо связаны — конвейер "
         "можно заменить, не меняя интерфейс.")

# ================= 10. Интерфейс: карта и динамика =================
s = prs.slides.add_slide(BLANK)
header(s, "Интерфейс: карта и сравнение городов")
image_fit(s, "app_obzor.png", 0.55, 1.6, 6.1, 5.0)
image_fit(s, "app_dinamika.png", 6.85, 1.6, 6.0, 5.0)
footer(s, 10)
notes(s, "Интерфейс — Streamlit. На карте города окрашены по концентрации "
         "за выбранный год, на второй странице — графики динамики и рейтинг "
         "городов.")

# ================= 11. Интерфейс: экопаспорт =================
s = prs.slides.add_slide(BLANK)
header(s, "Интерфейс: экопаспорт региона")
image_fit(s, "app_ekopasport.png", 0.7, 1.6, 8.3, 5.1)
bullets(s, 9.3, 1.85, 3.3, 4.5, [
    "Профиль региона лепестковой диаграммой.",
    "Веса блоков задаёт пользователь.",
    "Сценарий «что если» и выгрузка карточки в PNG.",
], size=15, space=12)
footer(s, 11)
notes(s, "Экопаспорт показывает профиль региона лепестковой диаграммой, позволяет "
         "менять веса блоков и проигрывать сценарий «что если». Карточку можно "
         "выгрузить в PNG.")

# ================= 12. Геймификация =================
s = prs.slides.add_slide(BLANK)
header(s, "Геймификация: учиться играя")
stat(s, 0.8, 1.75, 3.7, "48", "вопросов в квизе, 4 категории")
stat(s, 4.9, 1.75, 3.7, "10 %", "порог победы в «угадай год»")
stat(s, 9.0, 1.75, 3.7, "6", "страниц дашборда")
bullets(s, 0.8, 3.45, 11.7, 2.9, [
    "Питомец-хранитель региона: имя, аватар, регион; сытость растёт за верные ответы.",
    "Здоровье питомца зависит от индекса экопаспорта выбранного региона.",
    "Награда — раз в сутки; состояние хранится в SQLite и переживает перезапуск.",
], size=17, space=10)
footer(s, 12)
notes(s, "Чтобы приложение не было сухим справочником, добавлены квиз на 48 "
         "вопросов, режим «угадай год» с порогом 10 % и питомец, состояние "
         "которого зависит от региона.")

# ================= 13. Результаты анализа =================
s = prs.slides.add_slide(BLANK)
header(s, "Результаты анализа: динамика CO")
image_fit(s, "air_CO_by_city.png", 0.5, 1.55, 8.3, 4.7)
bullets(s, 9.0, 1.75, 3.7, 4.6, [
    "CO снижается в 8 городах из 12.",
    "Полоцк −44,9 мкг/м³ в год, Могилёв −42,7.",
    "Рост: Пинск +43,5, Гомель +11,9.",
    "NO₂: снижение в трёх городах, рост в Орше.",
], size=14, space=10)
footer(s, 13)
notes(s, "Главный содержательный результат: CO снижается в 8 городах из 12 — "
         "сильнее всего в Полоцке и Могилёве; в Пинске и Гомеле рост. По NO₂ "
         "снижение в трёх городах, рост в Орше.")

# ================= 14. Результаты и заключение =================
s = prs.slides.add_slide(BLANK)
header(s, "Результаты работы")
bullets(s, 0.8, 1.65, 7.3, 2.4, [
    "Собран и очищен единый набор данных из 5 официальных источников.",
    "Выполнен разведочный анализ: тренды, корреляции, аномалия 2020 года.",
    "Рассчитан экопаспорт регионов с настраиваемыми весами.",
    "Создан дашборд: 6 страниц и игровой модуль.",
    "Код, данные и записка — в git; сборка воспроизводится.",
], size=16, space=8)
panel(s, 8.4, 1.65, 4.1, 3.4)
txbox(s, 8.65, 1.82, 3.6, 0.35, "Проверено", size=16, bold=True, color=NAVY)
txbox(s, 8.65, 2.25, 3.6, 2.6,
      "•  юнит-тесты модулей\n•  smoke-тест всех страниц\n•  контрольные суммы\n"
      "•  ручная проверка интерфейса",
      size=13, color=GRAY, spacing=1.1)
txbox(s, 0.8, 4.35, 11.7, 1.5,
      "Заключение: цель достигнута — создана работающая система мониторинга, "
      "объединяющая данные, анализ и интерфейс.\n"
      "Развитие в дипломе: данные Белгидромета, PM2.5 и метеофакторы, "
      "автообновление рядов.",
      size=14, color=LIGHT)
footer(s, 14)
notes(s, "Итог: собран и очищен набор данных, выполнен анализ, построен экопаспорт, "
         "создан дашборд с шестью страницами и игровым модулем; всё проверено "
         "тестами и воспроизводимо. В дипломе планирую подключить данные "
         "Белгидромета и метеофакторы.")

# ================= 15. Спасибо =================
s = prs.slides.add_slide(BLANK)
band = s.shapes.add_shape(1, 0, Inches(3.2), W, Inches(0.08))
band.fill.solid()
band.fill.fore_color.rgb = ACCENT
band.line.fill.background()
band.shadow.inherit = False
txbox(s, 0.8, 2.3, 11.7, 0.9, "Спасибо за внимание!", size=40, bold=True,
      color=NAVY, align=PP_ALIGN.CENTER)
txbox(s, 0.8, 3.55, 11.7, 0.5, "Готова ответить на вопросы", size=18,
      color=LIGHT, align=PP_ALIGN.CENTER)
txbox(s, 0.8, 4.35, 11.7, 0.6,
      "Гапоник Ангелина Михайловна · группа А31ИТ1 · МГЭИ им. А.Д. Сахарова",
      size=13, color=LIGHT, align=PP_ALIGN.CENTER)
footer(s, 15)
notes(s, "Спасибо за внимание! Готова ответить на вопросы.")

DST.parent.mkdir(parents=True, exist_ok=True)
prs.save(DST)
print(f"saved: {DST}")
print(f"slides: {len(prs.slides)}")
