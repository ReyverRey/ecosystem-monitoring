"""Модерация пользовательского ввода: проверка на грубые и нецензурные слова.

Применяется к любым текстовым полям, которые вводит пользователь (имя, пароль,
имя питомца), — недопустимые слова отклоняются до записи в базу данных.
В сообщении об ошибке само слово не повторяется.
"""
import re

# Обход завуалированного написания: «х*у*й», «ххуууйй», «xуй» (латиница).
# Проверка ведётся по нормализованной строке: нижний регистр, «ё» -> «е»,
# замена похожих цифр и символов, удаление всего, кроме букв и цифр,
# схлопывание повторов букв.
_TRANSLIT = {"0": "о", "1": "и", "3": "е", "4": "а", "5": "с", "7": "т",
             "@": "а", "$": "с"}

_BANNED_PATTERNS = [
    # нецензурная лексика
    r"ху[йияе]",
    r"пизд", r"пзда",
    r"бля[дтх]", r"бл[еэ]д",
    # семейство «еб»: перед «еб» не стоят т/с/л/н/м/в, чтобы не ловить
    # «тебе», «себе», «неба», «хлеб», «Глеб»
    r"(?<![тслнмв])еб[аблунеиь]",
    r"мудак", r"мудо", r"говн", r"гавн", r"дерьм", r"дур[ья]",
    r"залуп", r"гандон", r"дроч", r"(?<!ко)манда", r"шлюх",
    r"сук[аиоуые]", r"жоп", r"срак", r"пидор", r"пидр", r"педик", r"гомосек",
    # оскорбления
    r"идиот", r"дебил", r"тупой", r"тупиц", r"тупог", r"дурак", r"дурач",
    r"урод", r"тварь", r"гнида", r"мерзавц", r"подонк", r"негодяй", r"гадин",
    r"скотин",
    # английский мат
    r"fuck", r"shit", r"bitch", r"cunt", r"dick", r"whore", r"slut",
    r"nigg", r"bastard", r"asshole",
]

_PATTERNS = [re.compile(p) for p in _BANNED_PATTERNS]

# Похожие латинские буквы -> кириллица (обход «xуй», «xyй» и т. п.);
# английский мат при этом проверяется по исходной форме строки.
_LAT2CYR = str.maketrans({"a": "а", "c": "с", "e": "е", "o": "о", "p": "р",
                          "x": "х", "y": "у", "k": "к", "m": "м", "b": "б"})

USERNAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё0-9_-]{3,20}$")
PETNAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё0-9 _.\-]{2,24}$")

_BLOCKED_MSG = "содержит недопустимые слова — выберите другое"


def _norm(text: str) -> str:
    t = str(text).lower().replace("ё", "е")
    for k, v in _TRANSLIT.items():
        t = t.replace(k, v)
    t = re.sub(r"[^0-9a-zа-я]", "", t)
    t = re.sub(r"(.)\1+", r"\1", t)
    return t


def is_clean(*texts) -> bool:
    """True, если ни одно из значений не содержит запрещённых слов."""
    for text in texts:
        norm = _norm(text)
        folded = norm.translate(_LAT2CYR)
        for pat in _PATTERNS:
            if pat.search(norm) or pat.search(folded):
                return False
    return True


def check_username(name) -> tuple:
    name = str(name or "").strip()
    if not is_clean(name):
        return False, f"Имя пользователя {_BLOCKED_MSG}"
    if not USERNAME_RE.match(name):
        return False, "Имя пользователя: 3–20 символов, буквы, цифры, дефис или подчёркивание"
    return True, ""


def check_pet_name(name) -> tuple:
    name = str(name or "").strip()
    if not is_clean(name):
        return False, f"Имя питомца {_BLOCKED_MSG}"
    if not PETNAME_RE.match(name):
        return False, "Имя питомца: 2–24 символа, буквы, цифры, пробел, точка или дефис"
    return True, ""


def check_password(pw) -> tuple:
    pw = str(pw or "")
    if len(pw) < 4 or len(pw) > 64:
        return False, "Пароль: от 4 до 64 символов"
    if not is_clean(pw):
        return False, f"Пароль {_BLOCKED_MSG}"
    return True, ""


def check_registration(username, password, pet_name) -> tuple:
    """Общая проверка при регистрации; возвращает первую ошибку."""
    for checker, value in ((check_username, username),
                           (check_password, password),
                           (check_pet_name, pet_name)):
        ok, msg = checker(value)
        if not ok:
            return False, msg
    return True, ""
