"""Презентация к защите курсового проекта «Мониторинг качества воздуха».

Запуск: python docs/build_presentation.py
Результат: docs/Презентация - Мониторинг экосистемы.pptx (16:9, 14 слайдов, заметки докладчика).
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
          align=PP_ALIGN.LEFT, italic=False, font=FONT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    lines = text.split("\n")
    for i, line in enumerate(lines):
        par = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        par.alignment = align
        run = par.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
        run.font.name = font
    return box


def bullets(slide, x, y, w, h, items, size=19, space=6):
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
    par = slide.shapes.add_textbox(Inches(0.8), Inches(0.45), Inches(11.7), Inches(0.9))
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
    line = slide.shapes.add_shape(1, Inches(0.8), Inches(1.32), Inches(2.2), Pt(3))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()
    line.shadow.inherit = False
    if subtitle:
        txbox(slide, 0.8, 1.45, 11.7, 0.5, subtitle, size=16, color=LIGHT)


def footer(slide, num):
    txbox(slide, 0.8, 7.02, 9.0, 0.3,
          "Мониторинг качества воздуха по городам Беларуси · МГЭИ им. А.Д. Сахарова",
          size=10, color=LIGHT)
    txbox(slide, 11.9, 7.02, 0.8, 0.3, str(num), size=11, color=LIGHT, align=PP_ALIGN.RIGHT)


def image_fit(slide, name, x, y, max_w, max_h):
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(Inches(max_w) / iw, Inches(max_h) / ih)
    w, h = int(iw * scale), int(ih * scale)
    pic = slide.shapes.add_picture(str(path), Inches(x), Inches(y), w, h)
    return pic


def table(slide, x, y, width, rows, col_ratios, size=13, row_h=0.36):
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
            par.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = par.add_run()
            run.text = str(value)
            run.font.size = Pt(size)
            run.font.bold = r == 0
            run.font.color.rgb = WHITE if r == 0 else GRAY
            run.font.name = FONT
    return tbl


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def stat(slide, x, y, w, value, label):
    box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w), Inches(1.25))
    box.fill.solid()
    box.fill.fore_color.rgb = PANEL
    box.line.fill.background()
    box.shadow.inherit = False
    txbox(slide, x + 0.15, y + 0.12, w - 0.3, 0.55, value, size=28, bold=True, color=ACCENT)
    txbox(slide, x + 0.15, y + 0.7, w - 0.3, 0.5, label, size=12, color=LIGHT)


# ---------- 1. Титул ----------
s = prs.slides.add_slide(BLANK)
band = s.shapes.add_shape(1, 0, 0, W, Inches(0.18))
band.fill.solid()
band.fill.fore_color.rgb = ACCENT
band.line.fill.background()
band.shadow.inherit = False
txbox(s, 0.8, 0.55, 11.7, 0.5,
      "МЕЖДУНАРОДНЫЙ ГОСУДАРСТВЕННЫЙ ЭКОЛОГИЧЕСКИЙ ИНСТИТУТ им. А.Д. САХАРОВА",
      size=13, color=LIGHT, align=PP_ALIGN.LEFT)
txbox(s, 0.8, 1.2, 11.7, 0.4, "Кафедра информационных технологий в экологии и медицине",
      size=13, color=LIGHT)
txbox(s, 0.8, 2.25, 11.7, 1.9,
      "СИСТЕМА МОНИТОРИНГА\nКАЧЕСТВА ВОЗДУХА\nПО ГОРОДАМ БЕЛАРУСИ",
      size=36, bold=True, color=NAVY)
txbox(s, 0.8, 4.35, 11.7, 0.5, "Курсовой проект", size=20, color=ACCENT, bold=True)
txbox(s, 0.8, 5.35, 6.4, 1.3,
      "Выполнила: студентка 4 курса группы А31ИТ1\nГапоник Ангелина Михайловна",
      size=15, color=GRAY)
txbox(s, 0.8, 6.6, 11.7, 0.4, "Минск, 2026", size=14, color=LIGHT)

panel = s.shapes.add_shape(1, Inches(8.9), Inches(1.9), Inches(3.7), Inches(3.55))
panel.fill.solid()
panel.fill.fore_color.rgb = PANEL
panel.line.fill.background()
panel.shadow.inherit = False
for i, (value, label) in enumerate([
        ("12", "городов с данными"),
        ("21", "год наблюдений"),
        ("5", "загрязняющих веществ")]):
    y = 2.15 + i * 1.12
    txbox(s, 9.1, y, 3.3, 0.5, value, size=26, bold=True, color=ACCENT)
    txbox(s, 9.1, y + 0.45, 3.3, 0.4, label, size=12, color=LIGHT)
notes(s, "Добрый день! Тема моего курсового проекта – «Система мониторинга качества "
         "воздуха по городам Беларуси». Работа выполнена на кафедре информационных "
         "технологий в экологии и медицине. В рамках проекта разработан работающий "
         "программный продукт: конвейер обработки данных, аналитика и интерактивный "
         "дашборд.")

# ---------- 2. Актуальность ----------
s = prs.slides.add_slide(BLANK)
header(s, "Актуальность")
bullets(s, 0.8, 1.75, 7.3, 4.6, [
    "Качество воздуха определяет здоровье населения, но официальные данные "
    "публикуются в виде ежегодников и плохо пригодны для сравнения.",
    "Пользователю нужен инструмент, который показывает динамику, сравнивает города "
    "и объясняет обстановку простым языком.",
    "Официальная статистика доступна в машинно-читаемом виде — её можно обрабатывать "
    "автоматически и воспроизводимо.",
], size=19)
stat(s, 8.6, 1.85, 3.9, "87", "стационарных пунктов наблюдения")
stat(s, 8.6, 3.3, 3.9, "26", "городов в сети НСМОС")
stat(s, 8.6, 4.75, 3.9, "21 год", "наблюдений по 12 городам")
footer(s, 2)
notes(s, "Государственная сеть мониторинга охватывает 26 городов и 87 пунктов "
         "наблюдения, но публикуемые данные — это справочники и ежегодники. Чтобы "
         "понять динамику, приходится вручную собирать таблицы. Мой проект превращает "
         "эти данные в наглядный инструмент.")

# ---------- 3. Цель и задачи ----------
s = prs.slides.add_slide(BLANK)
header(s, "Цель и задачи")
txbox(s, 0.8, 1.65, 11.7, 0.9,
      "Цель — разработка информационной системы мониторинга качества воздуха "
      "по городам Беларуси: конвейер данных, разведочный анализ, сводная оценка "
      "регионов и интерактивный дашборд.", size=18, bold=False)
bullets(s, 0.8, 2.85, 11.7, 3.9, [
    "обзор предметной области, методов анализа и существующих систем;",
    "сбор данных о воздухе, воде и отходах из официальных источников;",
    "конвейер извлечения и очистки с указанием источника у каждого значения;",
    "разведочный анализ: динамика, тренды, связи между показателями;",
    "экопаспорт региона с составным индексом и режимом сценариев;",
    "дашборд с элементами геймификации для популяризации экологии.",
], size=18, space=8)
footer(s, 3)
notes(s, "Цель работы — создать полноценную информационную систему, а не только "
         "набор графиков. Задачи охватывают весь цикл: от разбора исходных публикаций "
         "до веб-интерфейса с обучающими режимами.")

# ---------- 4. Данные ----------
s = prs.slides.add_slide(BLANK)
header(s, "Исходные данные", "Официальная статистика: Белстат, SDMX API, Минприроды")
rows = [
    ["Источник", "Что берём", "Период"],
    ["Белстат, A.2", "концентрации CO, NO2, PM10, SO2, O3 и ПДК", "2005–2025"],
    ["Белстат, C.1–C.16", "водные ресурсы, водоотведение, биогены", "1990–2025"],
    ["Белстат, I.1", "образование отходов и ТКО", "2005–2025"],
    ["SDMX API", "сброс вод и отходы по областям", "2021–2025"],
    ["Минприроды, RTF", "движение отходов по областям", "2025"],
]
table(s, 0.8, 2.0, 11.7, rows, [3.2, 6.0, 2.2], size=13)
bullets(s, 0.8, 4.7, 11.7, 1.9, [
    "Единый tidy-датасет: одна строка — одно измерение, у каждого значения файл-источник.",
    "Ядро — CO и NO2: 12 городов × 21 год без пропусков; PM10, SO2, O3 фрагментарны.",
], size=16)
footer(s, 4)
notes(s, "Данные взяты из открытых публикаций Белстата, API портала статистики "
         "и отчётов Минприроды. Ключевое решение — tidy-формат с полем источника "
         "у каждого значения: любую цифру можно проследить до конкретного файла.")

# ---------- 5. Конвейер ----------
s = prs.slides.add_slide(BLANK)
header(s, "Архитектура: конвейер обработки данных")
image_fit(s, "architecture.png", 0.9, 1.6, 11.6, 4.3)
bullets(s, 0.8, 6.05, 11.7, 0.9, [
    "6739 строк по воздуху; доля непустых значений 79 %; контрольные суммы по регионам сходятся.",
], size=15)
footer(s, 5)
notes(s, "Архитектура — последовательный конвейер: источники, извлечение, очистка, "
         "tidy-датасеты, аналитика и дашборд. Каждый этап можно перезапустить "
         "отдельно, а источник заменить, не меняя интерфейс.")

# ---------- 6. Разведочный анализ ----------
s = prs.slides.add_slide(BLANK)
header(s, "Разведочный анализ: динамика CO")
image_fit(s, "air_CO_by_city.png", 0.5, 1.5, 8.4, 4.6)
bullets(s, 9.15, 1.7, 3.6, 4.6, [
    "Снижение CO в 8 городах из 12.",
    "Полоцк −44,9 мкг/м³ в год, Могилёв −42,7.",
    "Рост: Пинск +43,5, Гомель +11,9.",
    "Метод Тейла–Сена устойчив к выбросам.",
], size=15, space=10)
footer(s, 6)
notes(s, "Основной результат анализа воздуха — устойчивое снижение оксида углерода "
         "в восьми городах. При этом в Пинске и Гомеле концентрация растёт, что "
         "требует внимания. Оценка выполнена робастным методом Тейла–Сена "
         "с доверительными интервалами.")

# ---------- 7. Тренды и 2020 ----------
s = prs.slides.add_slide(BLANK)
header(s, "Тренды и аномалия 2020 года")
rows = [
    ["Город", "Наклон CO, мкг/м³ в год", "Значимость"],
    ["Полоцк", "−44,9", "да"],
    ["Могилев", "−42,7", "да"],
    ["Новополоцк", "−32,1", "да"],
    ["Гродно", "−30,9", "да"],
    ["Пинск", "+43,5", "да"],
    ["Гомель", "+11,9", "да"],
]
table(s, 0.8, 1.9, 5.6, rows, [2.6, 3.0, 2.0], size=13, row_h=0.42)
bullets(s, 6.9, 1.8, 5.6, 4.6, [
    "NO2: снижение в Витебске, Минске и Светлогорске, рост в Орше.",
    "PM10: значимое снижение только в Минске и Гродно.",
    "2020 год неоднороден: NO2 и CO снизились, но PM10 в Минске вырос на 30,8 %.",
    "Причина — сочетание метеоусловий и снижения нагрузки, а не один фактор.",
], size=15, space=10)
footer(s, 7)
notes(s, "По диоксиду азота снижение в трёх городах и рост в Орше. Отдельный вывод "
         "касается 2020 года: он не является единой аномалией — часть показателей "
         "упала, а PM10 в Минске вырос почти на треть. Это показывает, что "
         "метеорология сопоставима по вкладу с антропогенным фактором.")

# ---------- 8. Экопаспорт ----------
s = prs.slides.add_slide(BLANK)
header(s, "Экопаспорт регионов", "Составной индекс: воздух + вода + отходы, шкала 0–100")
rows = [
    ["Регион", "Воздух", "Вода", "Отходы", "Индекс"],
    ["Гродненская", "100,0", "90,9", "96,0", "95,6"],
    ["Могилевская", "52,4", "100,0", "92,0", "81,5"],
    ["Витебская", "57,1", "83,2", "100,0", "80,1"],
    ["Гомельская", "50,9", "73,2", "85,0", "69,7"],
    ["г. Минск", "87,5", "0,0", "93,3", "60,3"],
    ["Брестская", "0,0", "23,1", "96,9", "40,0"],
    ["Минская", "—", "65,5", "0,0", "32,8"],
]
table(s, 0.8, 2.0, 6.9, rows, [2.6, 1.6, 1.4, 1.6, 1.5], size=12, row_h=0.4)
bullets(s, 8.0, 2.0, 4.5, 4.3, [
    "100 баллов — лучшее значение среди регионов.",
    "Веса блоков задаёт пользователь.",
    "Режим «что если»: изменение показателя на % и пересчёт индекса.",
    "Результат — сценарная оценка, не официальная.",
], size=15, space=10)
footer(s, 8)
notes(s, "Экопаспорт сводит три блока в один индекс. Лидирует Гродненская область, "
         "замыкает Минская из-за крупнейшего объекта калийной промышленности. "
         "Пользователь может менять веса блоков и проигрывать сценарии — это "
         "сценарная оценка, о чём прямо сказано в интерфейсе.")

# ---------- 9. Интерфейс: карта и динамика ----------
s = prs.slides.add_slide(BLANK)
header(s, "Интерфейс: карта и сравнение городов")
image_fit(s, "app_obzor.png", 0.6, 1.55, 6.0, 4.9)
image_fit(s, "app_dinamika.png", 6.9, 1.55, 5.9, 4.9)
footer(s, 9)
notes(s, "Дашборд на Streamlit: карта с окраской городов по концентрации за выбранный "
         "год и страница сравнения с графиками и рейтингом. Всё работает локально, "
         "без доступа к сети.")

# ---------- 10. Экопаспорт в интерфейсе ----------
s = prs.slides.add_slide(BLANK)
header(s, "Интерфейс: экопаспорт и сценарии")
image_fit(s, "app_ekopasport.png", 0.8, 1.55, 8.3, 5.1)
bullets(s, 9.4, 1.8, 3.3, 4.6, [
    "Лепестковая диаграмма профиля региона.",
    "Сравнение «сейчас / сценарий».",
    "Выгрузка карточки в PNG одной кнопкой.",
], size=15, space=12)
footer(s, 10)
notes(s, "Страница экопаспорта: профиль региона, сценарий и рейтинг. Карточку можно "
         "скачать одной кнопкой — удобно для отчётов и презентаций.")

# ---------- 11. Геймификация ----------
s = prs.slides.add_slide(BLANK)
header(s, "Геймификация: учиться играя")
stat(s, 0.8, 1.8, 3.7, "48", "вопросов в квизе по 4 категориям")
stat(s, 4.9, 1.8, 3.7, "10 %", "порог победы в режиме «угадай год»")
stat(s, 9.0, 1.8, 3.7, "6", "страниц в дашборде")
bullets(s, 0.8, 3.6, 11.7, 2.9, [
    "Питомец-хранитель региона: имя, аватар, регион; сытость растёт за верные ответы.",
    "Здоровье питомца зависит от индекса экопаспорта выбранного региона.",
    "Вопросы, генерируемые автоматически из набора данных, — бесконечная практика.",
    "Награда за один вопрос — не чаще раза в сутки, состояние хранится в SQLite.",
], size=17, space=9)
footer(s, 11)
notes(s, "Чтобы приложение не оставалось сухим справочником, добавлен игровой модуль: "
         "квиз, режим «угадай год» и питомец, который зависит от состояния региона. "
         "Это делает изучение экологии вовлекающим.")

# ---------- 12. Технологии ----------
s = prs.slides.add_slide(BLANK)
header(s, "Технологии и контроль качества")
rows = [
    ["Слой", "Инструменты"],
    ["Данные", "Python, pandas, openpyxl, SDMX API"],
    ["Анализ", "numpy, scipy, matplotlib, plotly"],
    ["Приложение", "Streamlit, plotly, SQLite"],
    ["Качество", "юнит-тесты, smoke-тест, git"],
]
table(s, 0.8, 1.9, 7.4, rows, [2.4, 6.4], size=14, row_h=0.5)
bullets(s, 8.7, 2.0, 3.8, 3.9, [
    "Офлайн-режим.",
    "Запуск одной командой.",
    "Тесты всех страниц.",
    "Воспроизводимость сборки.",
], size=15, space=12)
footer(s, 12)
notes(s, "Стек — Python и Streamlit. Приложение запускается одной командой, работает "
         "без сети, покрыто юнит-тестами и smoke-тестом по всем страницам. Данные "
         "и код лежат в git.")

# ---------- 13. Выводы ----------
s = prs.slides.add_slide(BLANK)
header(s, "Выводы")
bullets(s, 0.8, 1.7, 11.7, 4.8, [
    "Разработана информационная система мониторинга качества воздуха по 12 городам Беларуси.",
    "Собран и очищен единый набор данных из пяти официальных источников с прослеживаемостью.",
    "Выполнен разведочный анализ: CO снижается в 8 городах из 12, выявлены Пинск и Гомель как зоны роста.",
    "Разработан экопаспорт регионов с настраиваемыми весами и сценариями.",
    "Создан дашборд с шестью страницами и игровым модулем; качество подтверждено тестами.",
], size=18, space=10)
footer(s, 13)
notes(s, "Подводя итог: задачи решены полностью — от сбора данных до работающего "
         "приложения. Получены и содержательные результаты: устойчивое снижение CO "
         "в большинстве городов и локальные зоны роста.")

# ---------- 14. Перспективы ----------
s = prs.slides.add_slide(BLANK)
header(s, "Перспективы дипломного проекта")
bullets(s, 0.8, 1.7, 11.7, 3.6, [
    "Подключение данных Белгидромета: часовые и суточные ряды через тот же интерфейс источника.",
    "Расширение перечня веществ: PM2.5, NO2, SO2 и метеорологические факторы.",
    "Автоматическое обновление данных по расписанию.",
    "Расширение до 26 городов сети НСМОС и оценка качества данных.",
], size=18, space=10)
txbox(s, 0.8, 5.6, 11.7, 0.9, "Спасибо за внимание!", size=32, bold=True, color=ACCENT)
footer(s, 14)
notes(s, "В дипломной работе планирую подключить оперативные данные Белгидромета, "
         "добавить мелкодисперсные частицы и метеофакторы, автоматизировать "
         "обновление и расширить охват до всех 26 городов сети. Спасибо за внимание, "
         "готов(а) ответить на вопросы.")

DST.parent.mkdir(parents=True, exist_ok=True)
prs.save(DST)
print(f"saved: {DST}")
print(f"slides: {len(prs.slides)}")
