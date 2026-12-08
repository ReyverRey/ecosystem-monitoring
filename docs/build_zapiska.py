"""Сборка пояснительной записки курсового проекта по требованиям БГУ (МГЭИ).

Формат: A4, поля 30/10/20/20 мм, Times New Roman 14 pt, интервал 1,5,
абзацный отступ 1,25 см; заголовки структурных частей и глав — прописными
по центру, полужирные, 16 pt; разделы — с абзацного отступа, 15 pt;
рисунки и таблицы нумеруются по главам (2.1, 3.4); тире только короткое (–);
номера страниц — внизу по центру, на титуле нет.

Запуск: python docs/build_zapiska.py  -> docs/Курсовая записка - Мониторинг экосистемы.docx
"""
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
DST = ROOT / "docs" / "Курсовая записка - Мониторинг экосистемы.docx"

doc = Document()

# ---------- стили ----------
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(14)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = normal.paragraph_format
pf.line_spacing = 1.5
pf.first_line_indent = Cm(1.25)
pf.space_before = Pt(0)
pf.space_after = Pt(0)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

h1s = doc.styles["Heading 1"]
h1s.font.name = "Times New Roman"
h1s.font.size = Pt(16)
h1s.font.bold = True
h1s.font.color.rgb = RGBColor(0, 0, 0)
h1s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
h1s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
h1s.paragraph_format.space_before = Pt(0)
h1s.paragraph_format.space_after = Pt(21)
h1s.paragraph_format.line_spacing = 1.5
h1s.paragraph_format.first_line_indent = Cm(0)

h2s = doc.styles["Heading 2"]
h2s.font.name = "Times New Roman"
h2s.font.size = Pt(15)
h2s.font.bold = True
h2s.font.color.rgb = RGBColor(0, 0, 0)
h2s.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
h2s.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
h2s.paragraph_format.first_line_indent = Cm(1.25)
h2s.paragraph_format.space_before = Pt(14)
h2s.paragraph_format.space_after = Pt(14)
h2s.paragraph_format.line_spacing = 1.5

def _force_style_font(style, name="Times New Roman"):
    """Тема Word (majorHAnsi) перебивает w:ascii — убираем theme-атрибуты."""
    rPr = style.element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rFonts.get(qn(attr)) is not None:
            del rFonts.attrib[qn(attr)]
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rFonts.set(qn(attr), name)


for _st_name in ("Normal", "Heading 1", "Heading 2", "Heading 3", "Title",
                 "List Bullet"):
    try:
        _force_style_font(doc.styles[_st_name])
    except KeyError:
        pass

# оглавление — Times New Roman 14, чёрный (встроенные стили Word TOC1/TOC2)
for _sid in ("TOC1", "TOC2"):
    for _st in doc.styles.element.findall(qn("w:style")):
        if _st.get(qn("w:styleId")) != _sid:
            continue
        _rPr = _st.find(qn("w:rPr"))
        if _rPr is None:
            _rPr = OxmlElement("w:rPr")
            _st.append(_rPr)
        for _tag in ("w:rFonts", "w:sz", "w:szCs", "w:color", "w:b", "w:i"):
            for _el in _rPr.findall(qn(_tag)):
                _rPr.remove(_el)
        _rf = OxmlElement("w:rFonts")
        for _attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            _rf.set(qn(_attr), "Times New Roman")
        _rPr.append(_rf)
        for _tag, _val in (("w:sz", "28"), ("w:szCs", "28")):
            _el = OxmlElement(_tag)
            _el.set(qn("w:val"), _val)
            _rPr.append(_el)
        _color = OxmlElement("w:color")
        _color.set(qn("w:val"), "000000")
        _rPr.append(_color)
        _b = OxmlElement("w:b")
        _b.set(qn("w:val"), "0")
        _rPr.append(_b)

sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin, sec.right_margin = Cm(3.0), Cm(1.0)
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)
sec.different_first_page_header_footer = True

# ---------- нумерация страниц (внизу по центру) ----------
foot_par = sec.footer.paragraphs[0]
foot_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
foot_par.paragraph_format.first_line_indent = Cm(0)
fld_page = OxmlElement("w:fldSimple")
fld_page.set(qn("w:instr"), "PAGE")
r_pg = OxmlElement("w:r")
t_pg = OxmlElement("w:t")
t_pg.text = "2"
r_pg.append(t_pg)
fld_page.append(r_pg)
foot_par._p.append(fld_page)
for run in foot_par.runs:
    run.font.size = Pt(12)

# ---------- помощники ----------
fig_n = 0
tab_n = 0
chapter = 0
_bpending = {"brk": False}


def _consume_break(par):
    if _bpending["brk"]:
        par.paragraph_format.page_break_before = True
        _bpending["brk"] = False


def p(text, indent=True, bold=False, align=None, size=None, italic=False):
    par = doc.add_paragraph()
    if not indent:
        par.paragraph_format.first_line_indent = Cm(0)
    if align is not None:
        par.alignment = align
    run = par.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    return par


def h1x(text):
    """Крупный заголовок вне оглавления (ЗАДАНИЕ, РЕФЕРАТ)."""
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(30)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _consume_break(par)
    run = par.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(16)


def h1(text):
    """Структурная часть или глава. Глава — номер и заголовок с новой строки."""
    global chapter, tab_n, fig_n
    if text.startswith("ГЛАВА"):
        num, title = text.split(". ", 1)
        chapter = int(num.split()[-1])
        tab_n = 0
        fig_n = 0
        par = doc.add_heading(level=1)
        _consume_break(par)
        par.add_run(num)
        par.add_run().add_break()
        par.add_run(title)
        return par
    par = doc.add_heading(text, level=1)
    _consume_break(par)
    return par


def h2(text):
    return doc.add_heading(text, level=2)


def bullets(items):
    for it in items:
        par = doc.add_paragraph(it, style="List Bullet")
        par.paragraph_format.first_line_indent = Cm(0)
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def code_block(lines, fs=10):
    for line in lines:
        par = doc.add_paragraph()
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        par.paragraph_format.space_after = Pt(0)
        par.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = par.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(fs)
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")


def formula(segments, num, width_cm=17.0):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(6)
    par.paragraph_format.space_after = Pt(6)
    par.paragraph_format.tab_stops.add_tab_stop(Cm(width_cm / 2), WD_TAB_ALIGNMENT.CENTER)
    par.paragraph_format.tab_stops.add_tab_stop(Cm(width_cm), WD_TAB_ALIGNMENT.RIGHT)
    par.add_run("\t")
    for text, is_sub in segments:
        run = par.add_run(text)
        run.font.subscript = is_sub
    par.add_run("\t(" + str(num) + ")")


def add_seq_caption(par, kind, number):
    """Номер пишется обычным текстом: поля Word при обновлении перенумеровали бы всё подряд."""
    run = par.add_run(number)
    run.font.size = Pt(12)


def table_caption(title):
    global tab_n
    tab_n += 1
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.space_before = Pt(8)
    par.paragraph_format.space_after = Pt(4)
    par.paragraph_format.line_spacing = 1.0
    par.paragraph_format.keep_with_next = True
    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = par.add_run("Таблица ")
    run.font.size = Pt(12)
    add_seq_caption(par, "Таблица", f"{chapter}.{tab_n}")
    run = par.add_run(f" – {title}")
    run.font.size = Pt(12)
    _attach_prev()


def _is_number(text):
    t = (str(text).strip().replace(" ", "").replace(",", ".")
         .replace("+", "").replace("–", "-").replace("—", "-")
         .replace("…", "...").replace("±", ""))
    if not t:
        return False
    return all(ch in "0123456789.-%" for ch in t)


def _attach_prev():
    """Абзац-упоминание перед таблицей/рисунком держим на той же странице."""
    for par in reversed(doc.paragraphs[:-1]):
        txt = par.text.strip()
        if len(txt) > 40:
            par.paragraph_format.keep_with_next = True
            return


def add_table(title, header, rows, widths=None, fs=10):
    table_caption(title)
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, text in enumerate(header):
        cell = hdr.cells[i]
        cell.text = ""
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        par = cell.paragraphs[0]
        par.paragraph_format.first_line_indent = Cm(0)
        par.paragraph_format.line_spacing = 1.0
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = par.add_run(text)
        run.bold = True
        run.font.size = Pt(fs)
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            cell = cells[i]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            par = cell.paragraphs[0]
            par.paragraph_format.first_line_indent = Cm(0)
            par.paragraph_format.line_spacing = 1.0
            # текст — по левому краю, числа — по центру
            par.alignment = (WD_ALIGN_PARAGRAPH.CENTER if _is_number(text)
                             else WD_ALIGN_PARAGRAPH.LEFT)
            run = par.add_run(str(text))
            run.font.size = Pt(fs)
    if widths:
        for i, w in enumerate(widths):
            for row in table.rows:
                row.cells[i].width = Cm(w)
    # строки не рвём между страницами, таблицу держим единым блоком
    last = len(table.rows) - 1
    for r, row in enumerate(table.rows):
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell in row.cells:
            for par in cell.paragraphs:
                if r < last:
                    par.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(filename, title, width_cm=15):
    global fig_n
    fig_n += 1
    _attach_prev()
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.keep_with_next = True
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run().add_picture(str(FIG / filename), width=Cm(width_cm))
    cap = doc.add_paragraph()
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.line_spacing = 1.0
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cap.add_run("Рисунок ")
    run.font.size = Pt(12)
    add_seq_caption(cap, "Рисунок", f"{chapter}.{fig_n}")
    run = cap.add_run(f" – {title}")
    run.font.size = Pt(12)


def appendix_head(letter, title):
    par = doc.add_heading(f"ПРИЛОЖЕНИЕ {letter}", level=1)
    par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _consume_break(par)
    tp = doc.add_paragraph()
    tp.paragraph_format.first_line_indent = Cm(0)
    tp.paragraph_format.space_after = Pt(18)
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = tp.add_run(title)
    run.bold = True
    run.font.size = Pt(14)


def page_break():
    _bpending["brk"] = True


TOPIC = "Система мониторинга качества воздуха по городам Беларуси"

# ---------- источники (алфавитный порядок: кириллица, затем латиница) ----------
SOURCES = [
    # кириллица
    "A.2. Качество атмосферного воздуха в городских населённых пунктах за 2005–2025 гг. "
    "[Электронный ресурс] // Национальный статистический комитет Республики Беларусь. "
    "– Режим доступа: https://www.belstat.gov.by. – Дата доступа: 26.11.2026.",
    "C.1, C.3, C.11, C.16. Водные ресурсы и сточные воды [Электронный ресурс] // "
    "Национальный статистический комитет Республики Беларусь. – Режим доступа: "
    "https://www.belstat.gov.by. – Дата доступа: 26.11.2026.",
    "I.1. Образование отходов за 2005–2025 гг. [Электронный ресурс] // Национальный "
    "статистический комитет Республики Беларусь. – Режим доступа: "
    "https://www.belstat.gov.by. – Дата доступа: 26.11.2026.",
    "Государственный водный кадастр. Водные ресурсы, их использование и качество вод "
    "[Электронный ресурс] // РУП «ЦНИИКИВР». – Режим доступа: https://cricuwr.by. – "
    "Дата доступа: 26.11.2026.",
    "Единая система сбора и учёта отходов [Электронный ресурс] // Министерство природных "
    "ресурсов и охраны окружающей среды Республики Беларусь. – Режим доступа: "
    "https://www.minpriroda.gov.by. – Дата доступа: 26.11.2026.",
    "Интерактивная информационно-аналитическая система распространения официальной "
    "статистической информации [Электронный ресурс] : SDMX API. – Режим доступа: "
    "https://dataportal.belstat.gov.by. – Дата доступа: 26.11.2026.",
    "Мониторинг атмосферного воздуха [Электронный ресурс] // Национальная система "
    "мониторинга окружающей среды Республики Беларусь. – Режим доступа: "
    "https://www.nsmos.by/environmental-monitoring. – Дата доступа: 26.11.2026.",
    "О Национальной системе мониторинга окружающей среды в Республике Беларусь : "
    "постановление Совета Министров Республики Беларусь от 14 июля 2003 г. № 949.",
    "Об экологической норме и правиле «Охрана окружающей среды и природопользование. "
    "Атмосферный воздух» : ЭкоНиП 17.08.06-001-2022.",
    "Состояние атмосферного воздуха в городах Республики Беларусь [Электронный ресурс] "
    "// Белгидромет. – Режим доступа: https://rad.org.by. – Дата доступа: 26.11.2026.",
    "Численность населения Республики Беларусь [Электронный ресурс] // Национальный "
    "статистический комитет Республики Беларусь. – Режим доступа: "
    "https://www.belstat.gov.by. – Дата доступа: 26.11.2026.",
    # латиница
    "AirMQ – общественный мониторинг качества воздуха [Электронный ресурс]. – Режим "
    "доступа: https://airmq.by. – Дата доступа: 26.11.2026.",
    "IQAir AirVisual : платформа качества воздуха [Электронный ресурс]. – Режим доступа: "
    "https://www.iqair.com. – Дата доступа: 26.11.2026.",
    "McKinney, W. Python for Data Analysis : data wrangling with pandas, NumPy and "
    "Jupyter / W. McKinney. – 3rd ed. – Sebastopol : O‘Reilly Media, 2022. – 582 p.",
    "pandas documentation [Электронный ресурс] : user guide. – Режим доступа: "
    "https://pandas.pydata.org/docs. – Дата доступа: 26.11.2026.",
    "Plotly Python Open Source Graphing Library [Электронный ресурс]. – Режим доступа: "
    "https://plotly.com/python. – Дата доступа: 26.11.2026.",
    "Python 3 Documentation [Электронный ресурс]. – Режим доступа: "
    "https://docs.python.org/3. – Дата доступа: 26.11.2026.",
    "Sen, P. K. Estimates of the regression coefficient based on Kendall’s tau / "
    "P. K. Sen // Journal of the American Statistical Association. – 1968. – Vol. 63, "
    "№ 324. – P. 1379–1389.",
    "SQLite Documentation [Электронный ресурс]. – Режим доступа: "
    "https://www.sqlite.org/docs.html. – Дата доступа: 26.11.2026.",
    "Streamlit Documentation [Электронный ресурс]. – Режим доступа: "
    "https://docs.streamlit.io. – Дата доступа: 26.11.2026.",
    "Theil, H. A rank-invariant method of linear and polynomial regression analysis / "
    "H. Theil // Nederl. Akad. Wetensch. Proc. – 1950. – Vol. 53. – P. 386–392, "
    "521–525, 1397–1412.",
    "Windy : интерактивная карта погоды [Электронный ресурс]. – Режим доступа: "
    "https://www.windy.com. – Дата доступа: 26.11.2026.",
]

REF = {"a2": 1, "c": 2, "i1": 3, "vod": 4, "otx": 5, "sdmx": 6, "nsmos": 7,
       "post": 8, "ekonip": 9, "rad": 10, "nas": 11, "airmq": 12, "iqair": 13,
       "mck": 14, "pandas": 15, "plotly": 16, "python": 17, "sen": 18,
       "sqlite": 19, "streamlit": 20, "theil": 21, "windy": 22}


def src(*keys):
    return "[" + ", ".join(str(REF[k]) for k in keys) + "]"


# ================= ТИТУЛЬНЫЙ ЛИСТ =================
def _tpar(text="", bold=False, size=None, align=WD_ALIGN_PARAGRAPH.CENTER,
          space_before=None, indent=None):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.15
    par.alignment = align
    if space_before:
        par.paragraph_format.space_before = Pt(space_before)
    if indent is not None:
        par.paragraph_format.left_indent = Cm(indent)
    run = par.add_run(text)
    run.bold = bold
    if size:
        run.font.size = Pt(size)
    return par


for _text, _bold in [
    ("МИНИСТЕРСТВО ОБРАЗОВАНИЯ РЕСПУБЛИКИ БЕЛАРУСЬ", True),
    ("БЕЛОРУССКИЙ ГОСУДАРСТВЕННЫЙ УНИВЕРСИТЕТ", True),
    ("МЕЖДУНАРОДНЫЙ ГОСУДАРСТВЕННЫЙ ЭКОЛОГИЧЕСКИЙ", True),
    ("ИНСТИТУТ им. А.Д. САХАРОВА", True),
    ("Кафедра информационных технологий в экологии и медицине", True),
]:
    _tpar(_text, bold=_bold)
_tpar()
_tpar()
_tpar()
_tpar("СИСТЕМА МОНИТОРИНГА КАЧЕСТВА ВОЗДУХА", bold=True)
_tpar("ПО ГОРОДАМ БЕЛАРУСИ", bold=True)
_tpar()
_tpar("Курсовая работа")
_tpar("направление специальности 6-05-0611-01")
_tpar("Информационные системы и технологии (в экологии)")
_tpar()
_tpar()
for _text in ("Гапоник Ангелина Михайловна", "", "_________________________"):
    _tpar(_text, indent=9.0, align=WD_ALIGN_PARAGRAPH.LEFT)
_tpar()
for _text in ("Научный руководитель:", "ст. преподаватель кафедры ИТЭиМ", "",
              "_________________________Е.В.Кот"):
    _tpar(_text, indent=9.0, align=WD_ALIGN_PARAGRAPH.LEFT)
_tpar()
for _text in ("Допустить к защите", "Заведующий кафедрой ИТЭиМ",
              "_____________ И.А. Тавгень", "«___» «_____________» 2026 г."):
    _tpar(_text, align=WD_ALIGN_PARAGRAPH.LEFT)
_tpar("Минск, 2026", space_before=135)
page_break()

# ================= ЗАДАНИЕ =================
for _i, (text, bold, center) in enumerate([
    ("Министерство образования Республики Беларусь", False, True),
    ("Белорусский государственный университет", False, True),
    ("Международный государственный экологический институт им. А.Д. Сахарова", False, True),
    ("Факультет мониторинга окружающей среды", False, True),
    ("Кафедра информационных технологий в экологии и медицине", False, True),
]):
    par = doc.add_paragraph()
    if _i == 0:
        _consume_break(par)
    par.paragraph_format.first_line_indent = Cm(0)
    par.paragraph_format.line_spacing = 1.0
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.add_run(text)
h1x("ЗАДАНИЕ НА КУРСОВУЮ РАБОТУ")
_L = WD_ALIGN_PARAGRAPH.LEFT
p("Студент Гапоник Ангелина Михайловна, 4 курс, группа А31ИТ1, факультет "
  "мониторинга окружающей среды.", indent=False, align=_L)
p("1. Тема курсовой работы: «" + TOPIC + "».", indent=False, align=_L)
p("2. Срок представления курсовой работы к защите: «___» _____________ 2026 г.",
  indent=False, align=_L)
p("3. Исходные данные для научного исследования: открытые публикации Национального "
  "статистического комитета Республики Беларусь (индикаторы A.2, C.1, C.3, C.11, "
  "C.16, I.1), данные SDMX API портала официальной статистики, отчёт Министерства "
  "природных ресурсов и охраны окружающей среды по областям.", indent=False, align=_L)
p("4. Содержание курсовой работы:", indent=False, align=_L)
p("4.1 Глава 1. Описание предметной области (разделы 1.1–1.3).", indent=False, align=_L)
p("4.2 Глава 2. Обоснование и описание инструментов реализации, математические "
  "модели (разделы 2.1–2.3).", indent=False, align=_L)
p("4.3 Глава 3. Реализация программного наполнения (разделы 3.1–3.5).", indent=False, align=_L)
p("", indent=False)
p("Руководитель курсовой работы _____________________", indent=False, align=_L)
p("подпись, дата, инициалы, фамилия", indent=False, size=10, align=_L)
p("", indent=False)
p("Задание принял к исполнению _____________________", indent=False, align=_L)
p("подпись, дата", indent=False, size=10, align=_L)
page_break()

# ================= РЕФЕРАТ (русский) =================
h1x("РЕФЕРАТ")
p("Курсовая работа 25 страниц, 3 рисунка, 7 таблиц, 22 источника, 3 приложения.",
  indent=False)
p("КЛЮЧЕВЫЕ СЛОВА: МОНИТОРИНГ, АТМОСФЕРНЫЙ ВОЗДУХ, ЗАГРЯЗНЯЮЩИЕ ВЕЩЕСТВА, "
  "АНАЛИЗ ВРЕМЕННЫХ РЯДОВ, ОЦЕНКА ТРЕНДОВ, ЭКОПАСПОРТ, ДАШБОРД, STREAMLIT, PYTHON.",
  indent=False, italic=True)
p("Актуальность исследования заключается в необходимости доступного программного "
  "инструмента, который объединяет официальные данные мониторинга качества воздуха, "
  "методы статистического анализа и удобный пользовательский интерфейс.")
p("Целью работы является разработка информационной системы мониторинга качества "
  "воздуха по городам Беларуси, включающей конвейер сбора и очистки данных, "
  "разведочный анализ, сводную оценку состояния регионов и интерактивный дашборд.")
p("Задачи: изучить предметную область и существующие системы мониторинга; собрать "
  "и очистить данные официальной статистики по воздуху, воде и отходам; выполнить "
  "разведочный анализ с оценкой трендов; разработать экопаспорт регионов "
  "и интерактивный дашборд.")
p("Применяемые информационные технологии: язык Python, библиотеки pandas, numpy "
  "и scipy для обработки и анализа данных, matplotlib и plotly для визуализации, "
  "Streamlit для веб-интерфейса, SQLite для хранения состояния пользователей, git "
  "и автоматические тесты для контроля качества.")
p("Результаты: создан воспроизводимый программный продукт – конвейер данных, "
  "аналитика, экопаспорт регионов и дашборд с шестью страницами и элементами "
  "геймификации; установлено значимое снижение концентрации CO в 8 городах из 12. "
  "Практическое применение – информирование населения, учебные цели и основа "
  "для дипломной работы.")
page_break()

# ================= РЭФЕРАТ (белорусский) =================
h1x("РЭФЕРАТ")
p("Курсавая работа 25 старонак, 3 рысункі, 7 табліц, 22 крыніцы, 3 дадаткі.",
  indent=False)
p("КЛЮЧАВЫЯ СЛОВЫ: МАНІТОРЫНГ, АТМАСФЕРНАЕ ПАВЕТРА, ЗАБРУДЖВАЛЬНЫЯ РЭЧЫВЫ, "
  "АНАЛІЗ ЧАСОВЫХ РАДАЎ, АЦЭНКА ТРЭНДАЎ, ЭКАПАШПАРТ, ДАШБОРД, STREAMLIT, PYTHON.",
  indent=False, italic=True)
p("Актуальнасць даследавання абумоўлена неабходнасцю даступнага праграмнага "
  "інструмента, які аб’ядноўвае афіцыйныя даныя маніторынгу якасці паветра, метады "
  "статыстычнага аналізу і зручны карыстальніцкі інтэрфейс.")
p("Мэтай работы з’яўляецца распрацоўка інфармацыйнай сістэмы маніторынгу якасці "
  "паветра па гарадах Беларусі, якая ўключае канвеер збору і ачысткі даных, "
  "разведачны аналіз, зводную ацэнку стану рэгіёнаў і інтэрактыўны дашборд.")
p("Задачы: вывучыць прадметную вобласць і існуючыя сістэмы маніторынгу; сабраць "
  "і ачысціць даныя афіцыйнай статыстыкі па паветры, вадзе і адходах; выканаць "
  "разведачны аналіз з ацэнкай трэндаў; стварыць экапашпарт рэгіёнаў "
  "і інтэрактыўны дашборд.")
p("Прымяняныя інфармацыйныя тэхналогіі: мова Python, бібліятэкі pandas, numpy "
  "і scipy для апрацоўкі і аналізу даных, matplotlib і plotly для візуалізацыі, "
  "Streamlit для вэб-інтэрфейсу, SQLite для захавання стану карыстальнікаў, git "
  "і аўтаматычныя тэсты для кантролю якасці.")
p("Вынікі: створаны прайгравальны праграмны прадукт – канвеер даных, аналітыка, "
  "экапашпарт рэгіёнаў і дашборд з шасцю старонкамі і элементамі гейміфікацыі; "
  "устаноўлена значнае зніжэнне канцэнтрацыі CO у 8 гарадах з 12. Практычнае "
  "прымяненне – інфармаванне насельніцтва, навучальныя мэты і аснова для дыпломнага "
  "праекта.")
page_break()

# ================= ABSTRACT (английский) =================
h1x("ABSTRACT")
p("Course work: 25 pages, 3 figures, 7 tables, 22 sources, 3 appendices.",
  indent=False)
p("KEYWORDS: MONITORING, AMBIENT AIR, POLLUTANTS, TIME SERIES ANALYSIS, TREND "
  "ESTIMATION, ECO-PASSPORT, DASHBOARD, STREAMLIT, PYTHON.", indent=False, italic=True)
p("The relevance of the study is determined by the need for an accessible software "
  "tool that combines official air quality monitoring data, statistical analysis "
  "methods and a convenient user interface.")
p("The aim of the work is to develop an information system for air quality monitoring "
  "in Belarusian cities, including a data collection and cleaning pipeline, exploratory "
  "analysis, a composite assessment of regions and an interactive dashboard.")
p("Tasks: to review the subject area and existing monitoring systems; to collect and "
  "clean official statistics on air, water and waste; to perform exploratory analysis "
  "with trend estimation; to develop regional eco-passports and an interactive "
  "dashboard.")
p("Information technologies applied: Python, pandas, numpy and scipy for data "
  "processing and analysis, matplotlib and plotly for visualization, Streamlit for the "
  "web interface, SQLite for user state storage, git and automated tests for quality "
  "control.")
p("Results: a reproducible software product has been created – a data pipeline, "
  "analytics, regional eco-passports and a six-page dashboard with gamification "
  "elements; a significant decrease in CO concentration was found in 8 of 12 cities. "
  "Practical application: public information, education and a basis for the diploma "
  "project.")
page_break()

# ================= СОДЕРЖАНИЕ =================
h1x("СОДЕРЖАНИЕ")
toc_par = doc.add_paragraph()
toc_par.paragraph_format.first_line_indent = Cm(0)
fld = OxmlElement("w:fldSimple")
fld.set(qn("w:instr"), 'TOC \\o "1-2" \\h \\z \\u')
r = OxmlElement("w:r")
t = OxmlElement("w:t")
t.text = "Оглавление будет обновлено при открытии документа"
r.append(t)
fld.append(r)
toc_par._p.append(fld)
page_break()

# ================= ВВЕДЕНИЕ =================
h1("ВВЕДЕНИЕ")
p("Качество атмосферного воздуха является одним из определяющих факторов здоровья "
  "населения и состояния окружающей среды. В крупных промышленных городах "
  "концентрации загрязняющих веществ формируются под воздействием выбросов "
  "автотранспорта, энергетики и промышленных предприятий и существенно изменяются "
  "в зависимости от метеорологических условий: при безветренной погоде "
  "и температурных инверсиях загрязнения накапливаются, а при сильном ветре "
  "и осадках – рассеиваются.")
p("В Республике Беларусь действует государственная сеть мониторинга атмосферного "
  "воздуха, охватывающая 26 промышленных городов. Результаты наблюдений публикуются "
  "Белгидрометом и Национальным статистическим комитетом в виде ежегодников, отчётов "
  "и машинно-читаемых таблиц. Однако эти материалы носят ретроспективный "
  "и справочный характер: чтобы понять, каким воздух был в разные годы, чем "
  "различаются города и какова динамика загрязнения, пользователю приходится "
  "самостоятельно разбирать разрозненные таблицы.")
p("Актуальность работы обусловлена необходимостью доступного программного "
  "инструмента, который объединяет официальные данные наблюдений, методы "
  "статистического анализа и удобный пользовательский интерфейс. Сводная оценка "
  "состояния регионов, наглядное сравнение городов и образовательные элементы "
  "позволяют пользователю не только видеть цифры, но и понимать экологическую "
  "обстановку, формируя экологическую грамотность.")
p("Цель курсовой работы – разработка информационной системы мониторинга качества "
  "воздуха по городам Беларуси, включающей конвейер сбора и очистки данных, "
  "разведочный анализ, сводную оценку состояния регионов и интерактивный дашборд.")
p("Для достижения цели решались следующие задачи: обзор предметной области, методов "
  "анализа и существующих систем мониторинга; сбор данных по атмосферному воздуху, "
  "поверхностным водам и отходам производства; построение конвейера извлечения "
  "и очистки данных с указанием файла-источника у каждого значения; разведочный "
  "анализ динамики, трендов и связей между показателями; разработка экопаспорта "
  "региона с составным индексом и режимом сценариев; разработка дашборда "
  "со страницами мониторинга и элементами геймификации.")
p("Объект исследования – процесс сбора, обработки и анализа данных о качестве "
  "атмосферного воздуха в городах Республики Беларусь.")
p("Предмет исследования – методы анализа данных о качестве воздуха и средства "
  "их визуализации.")
p("Работа состоит из введения, трёх глав, заключения, списка использованных "
  "источников и двух приложений. В первой главе описана предметная область "
  "и существующие системы, во второй – математические методы и инструменты "
  "реализации, в третьей – постановка задачи, конвейер обработки данных, результаты "
  "разведочного анализа, экопаспорт регионов и дашборд.")
page_break()

# ================= ГЛАВА 1 =================
h1("ГЛАВА 1. ОПИСАНИЕ ПРЕДМЕТНОЙ ОБЛАСТИ")
h2("1.1 Мониторинг качества воздуха в Республике Беларусь")
p(f"Мониторинг атмосферного воздуха – система наблюдений за состоянием "
  f"атмосферного воздуха, а также оценка основных тенденций изменения его качества "
  f"в целях своевременного выявления негативных воздействий природных "
  f"и антропогенных факторов {src('nsmos', 'post')}. В Республике Беларусь "
  f"мониторинг осуществляет Белгидромет в рамках Национальной системы мониторинга "
  f"окружающей среды (НСМОС). Государственная сеть включает 87 стационарных пунктов "
  f"наблюдения, автоматические станции непрерывного измерения и мобильную "
  f"лабораторию и охватывает 26 промышленных городов, а также Березинский "
  f"заповедник {src('nsmos')}.")
p("На автоматических станциях измерения проводятся непрерывно, на пунктах "
  "с дискретным режимом отбора проб – от 2 до 4 раз в сутки. Определяются "
  "концентрации основных загрязняющих веществ: твёрдых частиц (PM10, PM2.5), "
  "оксида углерода (CO), диоксида азота (NO2), диоксида серы (SO2), а также "
  "специфических загрязняющих веществ. Источники поступления основных веществ "
  "и установленные для них среднегодовые нормативы приведены в таблице 1.1; там же "
  "сопоставлен фактический средний уровень 2025 года по данным наблюдений.")
add_table("Загрязняющие вещества, нормативы и средний уровень 2025 года",
          ["Вещество", "Основные источники", "ПДК с.г., мкг/м3",
           "Среднее 2025, мкг/м3", "Доля ПДК, %"],
          [["CO", "неполное сгорание топлива: транспорт, котельные",
            "500", "526,2", "105"],
           ["NO2", "высокотемпературное горение: транспорт, энергетика",
            "40", "24,4", "61"],
           ["PM10", "пыль, сажа, вторичные аэрозоли", "40", "19,5", "49"],
           ["SO2", "сера в топливе, металлургия, химия", "50", "17,4", "35"],
           ["O3", "фотохимические реакции в атмосфере", "не установлена",
            "56,0", "–"]],
          widths=[2.2, 6.4, 2.8, 3.0, 2.2], fs=9)
p(f"По среднегодовым концентрациям наиболее напряжённая ситуация характерна "
  f"для оксида углерода: средний уровень 2025 года превышает среднегодовой "
  f"норматив, причём в отдельных городах превышение существенно выше. Для диоксида "
  f"азота, твёрдых частиц и диоксида серы средние уровни ниже нормативов, однако "
  f"в ряде городов наблюдаются отдельные годы с превышениями максимально разовых "
  f"и среднесуточных значений.")
p(f"Оценка качества воздуха выполняется с применением индекса качества "
  f"атмосферного воздуха (ИКАВ) в соответствии с экологическими нормами и "
  f"правилами ЭкоНиП 17.08.06-001-2022 {src('ekonip')}: индекс рассчитывается "
  f"по отношению измеренной концентрации к нормативу, дополнительно учитывается "
  f"число суток с превышением установленных значений. Для настоящей работы "
  f"использованы машинно-читаемые публикации Белстата: индикатор A.2 содержит "
  f"среднегодовые концентрации, нормативы и число суток с превышением по 12 городам "
  f"за 2005–2025 годы и образует основу исследования {src('a2')}.")
h2("1.2 Обзор существующих систем мониторинга")
p(f"Официальная информация о качестве воздуха публикуется Белгидрометом на порталах "
  f"rad.org.by и РИСАМОС в виде ежегодников и оперативных данных автоматических "
  f"станций {src('rad')}. Данные достоверны и являются эталонными, однако "
  f"представлены в форме отчётов и карт: сводной оценки состояния регионов, "
  f"удобных сравнений городов и наглядной многолетней динамики они не предлагают.")
p(f"Глобальные системы IQAir и Windy показывают карты и сводки по всему миру "
  f"{src('iqair', 'windy')}, однако для Беларуси опираются на спутниковые модели "
  f"и единичные станции, что снижает точность на локальном уровне. Общественная "
  f"платформа AirMQ собирает данные с недорогих датчиков {src('airmq')}; эти данные "
  f"открыты, но не являются официальными и не проходят эталонную поверку.")
p("Предлагаемая система отличается следующим: используются официальные данные "
  "наблюдений по 12 городам за 21 год; результаты анализа представлены в виде "
  "наглядных графиков, рейтингов и карт; дополнительно формируется сводная оценка "
  "состояния региона (экопаспорт) с режимом сценарного анализа; интерфейс включает "
  "элементы геймификации. Система работает офлайн: все данные локальны "
  "и воспроизводимы.")
h2("1.3 Преимущества разрабатываемой системы")
p("Проведённый обзор показал, что существующие решения закрывают лишь часть задач: "
  "официальные порталы публикуют достоверные данные, но не дают сводной оценки "
  "и удобных сравнений; глобальные сервисы показывают карту мира, но проигрывают "
  "в локальной точности; общественные платформы оперативны, но не гарантируют "
  "качество измерений.")
p("Предлагаемая система объединяет сильные стороны этих решений и дополняет их:")
bullets([
    "полнота истории: 12 городов за 21 год по единой методике в одном "
    "воспроизводимом наборе данных;",
    "сводная оценка: экопаспорт региона объединяет воздух, воду и отходы "
    "в один индекс – у официальных порталов такого нет;",
    "сценарный анализ: режим «что если» показывает, как изменение показателя "
    "повлияет на итоговый индекс;",
    "работа офлайн: приложение не зависит от внешних сервисов и запускается "
    "одной командой;",
    "образовательный модуль: квиз и питомец-хранитель формируют экологическую "
    "грамотность.",
])
p("Сопоставление систем по ключевым для пользователя критериям приведено "
  "в таблице 1.2.")
add_table("Сравнение систем по ключевым критериям",
          ["Критерий", "РИСАМОС", "IQAir, Windy", "AirMQ", "Разрабатываемая система"],
          [["Данные", "официальные", "модели и станции", "датчики сообщества",
            "официальные"],
           ["История", "ежегодники", "архив сервиса", "с момента установки",
            "21 год, 12 городов"],
           ["Сводная оценка региона", "нет", "нет", "нет", "есть (экопаспорт)"],
           ["Сценарии «что если»", "нет", "нет", "нет", "есть"],
           ["Работа офлайн", "нет", "нет", "нет", "да"],
           ["Образовательный модуль", "нет", "нет", "нет", "есть"]],
          widths=[3.6, 3.0, 3.4, 3.4, 3.6], fs=9)
p("Таким образом, система не заменяет официальные сервисы, а делает "
  "опубликованные данные понятными и сопоставимыми: пользователь видит не только "
  "цифры, но и динамику, рейтинг региона и последствия управленческих решений. "
  "В этом состоит её практическая ценность.")
page_break()

# ================= ГЛАВА 2 =================
h1("ГЛАВА 2. ОБОСНОВАНИЕ И ОПИСАНИЕ ИНСТРУМЕНТОВ РЕАЛИЗАЦИИ, МАТЕМАТИЧЕСКИЕ МОДЕЛИ")
h2("2.1 Математические методы анализа данных")
p("Данные о концентрациях загрязняющих веществ представляют собой временные ряды: "
  "последовательности измерений, упорядоченные по времени. Для них характерны "
  "годовая и сезонная изменчивость, тренды и влияние внешних факторов, прежде всего "
  "метеорологических: температуры воздуха, скорости и направления ветра, "
  "относительной влажности и атмосферных осадков. Безветренная погода "
  "и температурные инверсии способствуют накоплению загрязнений, а осадки "
  "и сильный ветер – рассеиванию.")
p("Описательная статистика и визуализация позволяют охарактеризовать уровень "
  "и изменчивость ряда: средние и экстремальные значения, распределения, динамику "
  "по годам и различия между городами. Для оценки долговременной тенденции "
  "используется робастный метод Тейла–Сена "
  f"{src('theil', 'sen')}: для каждой пары наблюдений вычисляется наклон, а оценкой "
  f"тренда служит медиана всех попарных наклонов")
formula([("b = med { (x", False), ("j", True), (" – x", False), ("i", True),
         (") / (j – i) },  1 ≤ i < j ≤ n", False)], 1)
p("где b – оценка наклона тренда; xi, xj – значения ряда в моменты i и j; "
  "n – число наблюдений. Формула (1) применяется в разделе 3.3 при оценке "
  "трендов концентраций.", indent=False)
p("В отличие от метода наименьших квадратов, медиана попарных наклонов устойчива "
  "к выбросам и аномальным годам, что важно для коротких рядов с пропусками. "
  "Доверительный интервал строится по порядковым статистикам попарных наклонов "
  "на уровне 95 %; тренд считается значимым, если интервал не содержит нуля.")
p("Корреляционный анализ применяется для выявления связей между показателями "
  f"воздуха, воды и отходов {src('mck')}. Коэффициент Пирсона измеряет линейную "
  f"связь, коэффициент Спирмена – монотонную (ранговую) связь и менее чувствителен "
  f"к выбросам. Результаты интерпретируются с оговоркой: ряды короткие и содержат "
  f"собственные тренды, поэтому корреляции могут отражать общую динамику, "
  f"а не причинно-следственные связи.")
p("Для построения сводных индексов используется линейная нормировка min–max: "
  "показатель переводится в шкалу от 0 до 100 по формуле")
formula([("x′ = 100 · (x – x", False), ("min", True), (") / (x", False),
         ("max", True), (" – x", False), ("min", True), (")", False)], 2)
p("где x – значение показателя; xmin и xmax – минимальное и максимальное значения "
  "среди сравниваемых регионов; x′ – нормированное значение в баллах. Направление "
  "шкалы выбирается так, чтобы 100 баллов соответствовали лучшему значению: "
  "для концентраций и объёмов сбросов и отходов лучшим считается минимальное "
  "значение.", indent=False)
p("Итоговый индекс региона – взвешенная сумма баллов блоков:")
formula([("I = (w", False), ("в", True), (" · x", False), ("в", True),
         (" + w", False), ("с", True), (" · x", False), ("с", True),
         (" + w", False), ("о", True), (" · x", False), ("о", True),
         (") / (w", False), ("в", True), (" + w", False), ("с", True),
         (" + w", False), ("о", True), (")", False)], 3)
p("где wв, wс, wо – веса блоков «воздух», «вода» и «отходы»; xв, xс, xо – баллы "
  "соответствующих блоков. Формулы (2) и (3) применяются в разделе 3.4 при расчёте "
  "экопаспорта региона.", indent=False)
h2("2.2 Обоснование выбора инструментов реализации")
p(f"Язык Python выбран как основной инструмент {src('python')}: он обладает "
  f"развитой экосистемой библиотек анализа данных, кроссплатформен и допускает "
  f"быструю разработку прототипов. Для обработки таблиц используется pandas "
  f"{src('pandas', 'mck')}: библиотека предоставляет единый табличный тип данных, "
  f"операции фильтрации, группировки и объединения, а также устойчивое чтение книг "
  f"xlsx через openpyxl. Статистические расчёты (медианы наклонов, коэффициенты "
  f"корреляции) выполняются средствами scipy и numpy.")
p(f"Визуализация разделена на два уровня: matplotlib строит статические графики "
  f"для отчётов и пояснительной записки, plotly – интерактивные графики и карты "
  f"для веб-интерфейса {src('plotly')}. Интерактивный дашборд реализован "
  f"на Streamlit {src('streamlit')}: фреймворк позволяет описать интерфейс "
  f"декларативно на Python, без отдельного фронтенда, и автоматически перезапускает "
  f"приложение при изменении кода. Альтернативы (Dash, Flask с шаблонами) требуют "
  f"существенно большего объёма кода для того же результата.")
p(f"Состояние пользователей и питомцев хранится в SQLite {src('sqlite')} – "
  f"встроенной базе данных, не требующей установки сервера; это соответствует "
  f"требованию работы офлайн и упрощает перенос приложения. Контроль версий ведётся "
  f"в git, зависимости зафиксированы в requirements.txt, качество подтверждается "
  f"автоматическими тестами.")
h2("2.3 Архитектура системы и состав исходных данных")
p("Архитектура системы представляет собой последовательный конвейер, показанный "
  "на рисунке 2.1: офлайн-файлы источников → извлечение → очистка и проверка схемы → "
  "tidy-датасеты → аналитика и признаки → дашборд. Такая организация обеспечивает "
  "воспроизводимость (каждый этап можно перезапустить отдельно), прослеживаемость "
  "и заменяемость источника данных без изменения кода аналитики и интерфейса. "
  "Полная структура программы приведена в приложении А.")
add_figure("architecture.png", "Архитектура системы: конвейер обработки данных", 14.0)
p(f"Исследование построено на открытых данных официальной статистики. Все источники "
  f"машинно-читаемы, что обеспечивает воспроизводимость конвейера без ручных "
  f"правок. Состав источников приведён в таблице 2.1.")
add_table("Источники исходных данных",
          ["Источник", "Что используется", "Формат и период"],
          [["Белстат, индикатор A.2", "концентрации CO, NO2, SO2, PM10, O3; ПДК",
            "xlsx, 2005–2025, 12 городов"],
           ["Белстат, C.1, C.3, C.11, C.16", "водные ресурсы, водоотведение, биогены",
            "xlsx, 1990–2025"],
           ["Белстат, индикатор I.1", "образование отходов и ТКО",
            "xlsx, 2005–2025"],
           ["dataportal.belstat.gov.by", "сброс вод и отходы по областям",
            "JSON API, 2021–2025"],
           ["Минприроды, отчёт по областям", "движение отходов по областям",
            "RTF, 2025"]],
          widths=[5.2, 7.6, 4.8], fs=9)
p(f"Уровень сопоставления блоков «воздух–вода–отходы» – область и город Минск: это "
  f"единственный разрез, общий для всех источников {src('a2', 'c', 'i1', 'sdmx', 'otx')}. "
  f"Покрытие данных по загрязняющим веществам приведено в таблице 2.2; ядром "
  f"являются ряды CO и NO2 (12 городов за 21 год без пропусков), показатели PM10, "
  f"SO2 и O3 фрагментарны.")
add_table("Покрытие данных по загрязняющим веществам",
          ["Загрязнитель", "Городов с данными", "Лет наблюдений (диапазон по городам)"],
          [["CO", "12", "21 (2005–2025)"],
           ["NO2", "12", "21 (2005–2025)"],
           ["PM10", "8", "11–19"],
           ["SO2", "8", "8–18"],
           ["O3", "6", "11–14"]],
          widths=[4.6, 4.6, 8.0], fs=10)
p("Единый набор данных приведён к tidy-формату (одна строка – одно измерение) "
  "и содержит поля: город, вещество, показатель, единица измерения, год, значение, "
  "зона наблюдения, примечание разборщика, файл-источник и лист-источник. Правила "
  "очистки: единые коды веществ (включая кириллическое написание «СО»); разбор "
  "значений по зонам наблюдения в отдельные строки; диапазоны заменяются средним "
  "с примечанием; пропуски не восстанавливаются; каждое значение сохраняет ссылку "
  "на источник.")
page_break()

# ================= ГЛАВА 3 =================
h1("ГЛАВА 3. РЕАЛИЗАЦИЯ ПРОГРАММНОГО НАПОЛНЕНИЯ")
h2("3.1 Постановка задачи и требования к системе")
p("Система предназначена для жителей, студентов и преподавателей, интересующихся "
  "экологической обстановкой в городах Беларуси. Пользователь должен иметь "
  "возможность увидеть состояние воздуха за выбранный год, проследить многолетнюю "
  "динамику, сравнить города и регионы и получить сводную оценку.")
p("Функциональные требования к системе:")
bullets([
    "F1–F2 – регистрация и личный питомец; карта городов за выбранный год;",
    "F3–F4 – анимация карты по годам; графики динамики и рейтинг городов;",
    "F5 – экопаспорт: составной индекс, веса блоков и режим «что если»;",
    "F6–F8 – квиз, режим «угадай год» и справка по приложению.",
])
p("Нефункциональные требования: работа без доступа к сети, запуск одной командой, "
  "интерфейс на русском языке, автоматические тесты и проверка ввода. Границы "
  "работы: система работает с годовыми агрегатами официальной статистики и не "
  "заменяет оперативные данные Белгидромета; сводные индексы – расчётные величины "
  "для сравнения регионов.")
h2("3.2 Конвейер сбора и очистки данных")
p(f"Конвейер реализован в виде набора скриптов, преобразующих исходные публикации "
  f"в tidy-датасеты. Реализованы разбор книг Белстата формата xlsx {src('a2', 'c', 'i1')}, "
  f"запросы к открытому SDMX API портала официальной статистики {src('sdmx')} "
  f"и разбор отчёта Минприроды формата RTF {src('otx')}.")
p("Особенности источников потребовали специальных решений. В книгах xlsx значения "
  "загрязнителей представлены не только числами, но и отметками об отсутствии "
  "данных, диапазонами и записями по зонам наблюдения (например, «1 (жилой район) "
  "71 (промышленный район)»). Разборщик преобразует такие записи в отдельные строки "
  "с признаком зоны, а диапазоны – в среднее значение с примечанием.")
p(f"В отчёте RTF числовые ячейки разделяются управляющими словами и при простом "
  f"извлечении текста слипаются; использован разбор по инварианту формата с проверкой "
  f"контрольных сумм {src('otx')}: итог удаления отходов сравнивается с суммой "
  f"подытогов. Запросы к SDMX API выполняются по одному году; значения сверены "
  f"с веб-интерфейсом портала.")
add_table("Качество данных конвейера",
          ["Набор данных", "Строк", "Со значением, %"],
          [["Воздух (A.2, 12 городов)", "6739", "79"],
           ["Отходы (I.1)", "677", "85"],
           ["Водные ресурсы (C.1)", "135", "100"],
           ["Водопользование (C.3)", "970", "89"],
           ["Сточные воды (C.16)", "168", "80"],
           ["Биогены (C.11)", "1176", "81"],
           ["Регионы: сброс вод (API)", "40", "100"],
           ["Регионы: отходы (RTF, 2025)", "72", "100"]],
          widths=[8.6, 3.6, 3.8], fs=10)
p("Значения, отсутствующие в источнике, не восстанавливаются: доля незаполненных "
  "значений фиксируется в отчёте о качестве и учитывается при выборе серий "
  "для анализа. Качество программного обеспечения контролируется юнит-тестами "
  "(разбор ячеек, вход, механика квиза, расчёт экопаспорта, фильтр ввода) "
  "и smoke-тестом всех страниц дашборда.")
h2("3.3 Разведочный анализ данных")
p(f"Разведочный анализ включал динамику концентраций по городам, оценку трендов "
  f"методом Тейла–Сена {src('theil', 'sen')} и корреляций. Динамика среднегодовой "
  f"концентрации CO по городам представлена на рисунке 3.1.")
add_figure("air_CO_by_city.png", "Динамика среднегодовой концентрации CO по городам, 2005–2025",
           7.5)
p("Оценка трендов выполнена робастным методом Тейла–Сена по формуле (1) "
  "с доверительным интервалом на уровне 95 %. Результаты для оксида углерода "
  "приведены в таблице 3.2. Значимое снижение концентрации CO установлено в 8 "
  "городах из 12, наиболее быстро – в Полоцке (–44,9 мкг/м3 в год) и Могилёве "
  "(–42,7); в Гомеле и Пинске наблюдается значимый рост (соответственно +11,9 "
  "и +43,5 мкг/м3 в год). В Бобруйске и Бресте тренд статистически незначим.")
add_table("Тренды среднегодовой концентрации CO по городам (Тейл–Сен, 95 % ДИ)",
          ["Город", "Наклон, мкг/м3 в год", "Доверительный интервал", "Значимость"],
          [["Бобруйск", "–11,4", "–33,4 … 22,9", "нет"],
           ["Брест", "+3,4", "–16,2 … 20,9", "нет"],
           ["Витебск", "–19,0", "–30,9 … –8,9", "да"],
           ["Гомель", "+11,9", "+9,5 … +14,5", "да"],
           ["Гродно", "–30,9", "–56,0 … –21,1", "да"],
           ["Минск", "–5,2", "–12,0 … –0,3", "да"],
           ["Могилев", "–42,7", "–53,5 … –33,5", "да"],
           ["Новополоцк", "–32,1", "–54,2 … –20,9", "да"],
           ["Орша", "–10,6", "–19,3 … –2,3", "да"],
           ["Пинск", "+43,5", "+25,6 … +59,8", "да"],
           ["Полоцк", "–44,9", "–62,3 … –21,3", "да"],
           ["Светлогорск", "–28,1", "–39,5 … –17,9", "да"]],
          widths=[4.0, 4.6, 5.4, 2.4], fs=9.5)
p("По NO2 значимое снижение отмечено в Витебске (–1,00 мкг/м3 в год), Минске "
  "(–0,36) и Светлогорске (–1,00), рост – в Орше (+0,48); по SO2 значим рост "
  "в Минске (+0,83 мкг/м3 в год); по озону трендов нет.")
p("Анализ 2020 года показал, что изменения к предыдущему году разнонаправлены: "
  "NO2 и CO в ряде городов снизились, однако PM10 в Минске вырос на 30,8 %, то есть "
  "вклад метеорологических условий сопоставим с влиянием антропогенного фактора.")
p("Корреляционный анализ на национальном уровне выявил обратную связь между NO2 "
  "и объёмом сброса сточных вод (–0,66 при уровне значимости 0,001) и между CO "
  "и образованием отходов (–0,60); ряды короткие, поэтому это может быть общая "
  "динамика, а не причинная связь.")
h2("3.4 Экопаспорт региона и режим сценариев")
p(f"Экопаспорт сводит воздух, воду и отходы региона в единый профиль по формулам "
  f"(2) и (3): блок «воздух» – среднее отношение концентрации к ПДК по городам "
  f"региона за пять лет; блок «вода» – объём сброса вод на душу населения "
  f"{src('nas')}; блок «отходы» – образование отходов на душу населения. Веса "
  f"задаёт пользователь; результаты при равных весах – в таблице 3.3.")
add_table("Экопаспорт регионов (баллы, 100 – лучшее значение среди регионов)",
          ["Регион", "Воздух", "Вода", "Отходы", "Индекс"],
          [["Гродненская область", "100,0", "90,9", "96,0", "95,6"],
           ["Могилевская область", "52,4", "100,0", "92,0", "81,5"],
           ["Витебская область", "57,1", "83,2", "100,0", "80,1"],
           ["Гомельская область", "50,9", "73,2", "85,0", "69,7"],
           ["г. Минск", "87,5", "0,0", "93,3", "60,3"],
           ["Брестская область", "0,0", "23,1", "96,9", "40,0"],
           ["Минская область", "нет данных", "65,5", "0,0", "32,8"]],
          widths=[5.6, 3.0, 3.0, 3.0, 3.4], fs=10)
p("Лидирует Гродненская область с индексом 95,6 балла: регион показывает лучшее "
  "качество воздуха и низкое образование отходов при умеренной нагрузке по воде. "
  "Минская область замыкает список из-за крупнейшего объекта калийной "
  "промышленности; её индекс рассчитан по двум блокам, поскольку города области "
  "не входят в перечень наблюдений за воздухом. Брестская область имеет высокие "
  "концентрации в воздухе, Минск – максимальный объём сброса сточных вод.")
p("Режим «что если» позволяет изменить любой показатель на заданный процент "
  "и пересчитать индекс теми же функциями нормировки, причём пересчёт выполняется "
  "для всех регионов, чтобы шкала оставалась сопоставимой; результат подписывается "
  "как сценарная оценка. Карточка региона выгружается в графическом формате одной "
  "кнопкой.")
h2("3.5 Дашборд и элементы геймификации")
p(f"Интерфейс реализован на Streamlit {src('streamlit')} и запускается одной "
  f"командой без доступа к сети. Для работы требуется регистрация: у каждого "
  f"пользователя есть аккаунт и свой питомец, состояние хранится в SQLite "
  f"{src('sqlite')}. Дашборд включает страницы: «Обзор», «Машина времени», "
  f"«Динамика и сравнение», «Тамагочи и квиз», «Экопаспорт» и «Помощь»; каждая "
  f"начинается с краткого объяснения назначения.")
p("Страница «Обзор» выводит число городов с данными, среднее значение и "
  "город-максимум; «Экопаспорт» (рисунок 3.2) – профиль региона в виде лепестковой "
  "диаграммы, сценарий и рейтинг регионов.")
add_figure("app_ekopasport.png", "Страница «Экопаспорт»: профиль региона и сценарий", 6.0)
p("Элементы геймификации реализованы в виде питомца – «хранителя региона». При "
  "регистрации выбираются имя, аватар и регион питомца. Сытость растёт за верные "
  "ответы в квизе, здоровье зависит от индекса экопаспорта региона; состояние "
  "хранится в SQLite и переживает перезапуск.")
p("Квиз: 48 вопросов по четырём категориям и вопросы из набора данных; награда "
  "за вопрос – раз в сутки. В режиме «угадай год» один год скрыт: пользователь "
  "ставит точку со своим значением и при отклонении до 10 % получает победу и еду.")
page_break()

# ================= ЗАКЛЮЧЕНИЕ =================
h1("ЗАКЛЮЧЕНИЕ")
p("В ходе курсовой работы разработана информационная система мониторинга качества "
  "воздуха по городам Беларуси, представляющая собой воспроизводимый программный "
  "продукт: конвейер сбора и очистки данных, разведочный анализ, экопаспорт "
  "регионов и интерактивный дашборд.")
p("Решены все поставленные задачи. Проведён обзор предметной области: рассмотрены "
  "система мониторинга, нормативы и существующие программные решения; "
  "сформулированы требования к системе. Собраны и очищены данные из пяти источников "
  "официальной статистики; каждый элемент итогового набора сопровождается ссылкой "
  "на файл-источник. Выполнен разведочный анализ: установлено значимое снижение CO "
  "в 8 городах из 12 и его рост в Гомеле и Пинске, проанализирована неоднородность "
  "аномалии 2020 года, оценены связи между блоками данных с указанием ограничений.")
p("Разработаны экопаспорт региона с составным индексом, настраиваемыми весами "
  "и режимом сценарного анализа, а также дашборд с шестью страницами и модулем "
  "геймификации: квиз из 48 вопросов, режим «угадай год» с точностью не хуже 10 % "
  "и питомец с состоянием в SQLite. Качество подтверждено юнит-тестами и "
  "smoke-тестом всех страниц.")
p("Практическая ценность состоит в готовом продукте, который запускается одной "
  "командой, работает без доступа к сети и может быть использован для "
  "информирования населения и учебных целей.")
p("Перспективы развития для дипломной работы: подключение данных Белгидромета "
  "(часовые и суточные ряды); расширение перечня загрязняющих веществ (PM2.5, NO2, "
  "SO2); включение метеорологических факторов; автоматическое обновление данных "
  "по расписанию; расширение списка городов до 26 населённых пунктов сети НСМОС.")
page_break()

# ================= СПИСОК ИСТОЧНИКОВ =================
h1("СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ")
for i, s in enumerate(SOURCES, 1):
    par = doc.add_paragraph()
    par.paragraph_format.first_line_indent = Cm(1.25)
    par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    par.paragraph_format.line_spacing = 1.5
    par.add_run(f"{i}. {s}")
page_break()

# ================= ПРИЛОЖЕНИЕ А =================
appendix_head("А", "Структура программы")
code_block([
    "air-quality-belarus/",
    "├── app/                           приложение",
    "│   ├── app.py                     дашборд (страницы, регистрация)",
    "│   ├── tamagotchi.py              питомец, квиз, SQLite",
    "│   ├── moderation.py              фильтр недопустимых слов",
    "│   └── questions.yaml             банк вопросов квиза",
    "├── src/",
    "│   ├── sources/fetch_belstat_api.py   запросы к SDMX API",
    "│   ├── clean/parse_belstat_a2.py      разбор воздуха",
    "│   ├── clean/parse_belstat_seis.py    разбор воды и отходов",
    "│   ├── clean/parse_minpriroda_rtf.py  разбор отчёта RTF",
    "│   ├── eda/eda_analysis.py            разведочный анализ",
    "│   ├── models/train_forecast.py       обучение и оценка моделей",
    "│   └── features/passport.py           экопаспорт регионов",
    "├── tests/test_units.py             юнит-тесты",
    "├── tests/test_app_smoke.py         smoke-тест страниц",
    "├── data/raw/                       исходные публикации",
    "├── data/processed/                 tidy-датасеты (CSV)",
    "├── reports/figures/                графики и скриншоты",
    "├── reports/EDA_выводы.md           выводы анализа",
    "├── docs/build_zapiska.py           сборка записки",
    "├── docs/build_presentation.py      сборка презентации",
    "├── docs/make_architecture.py       схема архитектуры",
    "├── .streamlit/config.toml          настройки интерфейса",
    "├── launch.py                       запуск дашборда",
    "├── Запуск дашборда.bat             ярлык запуска",
    "├── Остановить дашборд.bat          ярлык остановки",
    "├── requirements.txt",
    "└── README.md",
])
page_break()

# ================= ПРИЛОЖЕНИЕ Б =================
appendix_head("Б", "Фрагмент разбора исходной книги")
p("Функция parse_cell модуля src/clean/parse_belstat_a2.py преобразует содержимое "
  "ячейки книги Белстата в список измерений с признаком зоны наблюдения.", indent=False)
code_block([
    "VALUE_RE = re.compile(r\"(\\d+(?:[.,]\\d+)?)\")",
    "ZONE_RE  = re.compile(r\"\\(([^)]+)\\)\")",
    "RANGE_RE = re.compile(r\"^\\s*(\\d+(?:[.,]\\d+)?)\\s*[-–—]\\s*(\\d+(?:[.,]\\d+)?)\\s*$\")",
    "",
    "def parse_cell(text):",
    "    \"\"\"Возвращает список кортежей (value|None, zone|'', note|'').\"\"\"",
    "    if text is None:",
    "        return [(None, \"\", \"\")]",
    "    s = str(text).strip()",
    "    if s in (\"\", \"…\", \"...\", \"-\", \"—\"):",
    "        return [(None, \"\", \"\")]",
    "    try:",
    "        return [(float(s.replace(\",\", \".\")), \"\", \"\")]",
    "    except ValueError:",
    "        pass",
    "",
    "    m = RANGE_RE.match(s)",
    "    if m:",
    "        lo, hi = float(m.group(1)), float(m.group(2))",
    "        zone_m = ZONE_RE.search(s)",
    "        zone = zone_m.group(1) if zone_m else \"\"",
    "        return [((lo + hi) / 2, zone, f\"диапазон {s.strip()}\")]",
    "",
    "    # защита: если вне скобок остались буквы — это не число",
    "    if re.search(r\"[A-Za-zА-Яа-яЁё]\", ZONE_RE.sub(\"\", s)):",
    "        return [(None, \"\", f\"не разобрано: {s}\")]",
    "",
    "    # «1 (жилой район) 71 (пром. район)»",
    "    parts = re.findall(r\"([\\d.,\\s\\-–—]+)\\s*(?:\\(([^)]+)\\))?\", s)",
    "    out = []",
    "    for num_txt, zone in parts:",
    "        num_txt = num_txt.strip()",
    "        if not num_txt:",
    "            continue",
    "        rm = RANGE_RE.match(num_txt)",
    "        if rm:",
    "            lo, hi = float(rm.group(1)), float(rm.group(2))",
    "            out.append(((lo + hi) / 2, zone, f\"диапазон {num_txt}\"))",
    "        else:",
    "            vm = VALUE_RE.search(num_txt)",
    "            if vm:",
    "                out.append((float(vm.group(1).replace(\",\", \".\")), zone, \"\"))",
    "    return out or [(None, \"\", f\"не разобрано: {s}\")]",
])

# ================= постобработка: короткое тире =================
def fix_dashes(document):
    def fix_paragraph(par):
        for run in par.runs:
            if "—" in run.text:
                run.text = run.text.replace("—", "–")

    for par in document.paragraphs:
        fix_paragraph(par)
    for tbl in document.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for par in cell.paragraphs:
                    fix_paragraph(par)


fix_dashes(doc)

# ================= ПРИЛОЖЕНИЕ В =================
page_break()
appendix_head("В", "Листинг программы")
p("Приведены исходные тексты модулей программы. Файлы данных (банк вопросов "
  "квиза, tidy-датасеты) и служебные настройки в листинг не включены.",
  indent=False)
for _rel in (
    "launch.py",
    "app/app.py",
    "app/tamagotchi.py",
    "app/moderation.py",
    "src/sources/fetch_belstat_api.py",
    "src/clean/parse_belstat_a2.py",
    "src/clean/parse_belstat_seis.py",
    "src/clean/parse_minpriroda_rtf.py",
    "src/eda/eda_analysis.py",
    "src/models/train_forecast.py",
    "src/features/passport.py",
    "tests/test_units.py",
    "tests/test_app_smoke.py",
):
    _fh = doc.add_paragraph()
    _fh.paragraph_format.first_line_indent = Cm(0)
    _fh.paragraph_format.space_before = Pt(12)
    _fh.paragraph_format.space_after = Pt(2)
    _fh.paragraph_format.line_spacing = 1.0
    _fh.alignment = WD_ALIGN_PARAGRAPH.LEFT
    _hr = _fh.add_run(_rel)
    _hr.bold = True
    _hr.font.name = "Times New Roman"
    _hr.font.size = Pt(11)
    _lines = [
        ln.expandtabs(4).rstrip() if ln.strip() else ""
        for ln in (ROOT / _rel).read_text(encoding="utf-8").splitlines()
    ]
    code_block(_lines, fs=10)

DST.parent.mkdir(parents=True, exist_ok=True)
doc.save(DST)
print(f"saved: {DST}")
print(f"figures: {fig_n}, tables: {tab_n}, paragraphs: {len(doc.paragraphs)}")
