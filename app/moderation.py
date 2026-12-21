"""Проверка имени пользователя, пароля и имени питомца перед сохранением."""
import re

from detected_profanity.lexicon import EN_FORMS, RU_FORMS, TRANSLIT_FORMS

# Готовый словарь библиотеки хранится вне программы и работает без сети.
_VOCABULARY = frozenset(RU_FORMS + EN_FORMS + TRANSLIT_FORMS)
_BLOCKED_WORDS = ("дурак", "балбес")
_LOOKALIKES = str.maketrans({
    "ё": "е", "0": "о", "1": "и", "3": "е", "4": "а", "5": "с", "7": "т",
    "@": "а", "$": "с", "a": "а", "c": "с", "e": "е", "o": "о", "p": "р",
    "x": "х", "y": "у", "k": "к", "m": "м", "b": "б",
})

USERNAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё0-9_-]{3,20}$")
PETNAME_RE = re.compile(r"^[A-Za-zА-Яа-яЁё0-9 _.\-]{2,24}$")

_BLOCKED_MSG = "содержит недопустимые слова — выберите другое"


def _norm(text: str) -> str:
    """Учитываем похожие буквы, повторения и разделители в словах."""
    folded = text.lower().translate(_LOOKALIKES)
    joined = re.sub(r"[^0-9a-zа-я]", "", folded)
    return re.sub(r"(.)\1+", r"\1", joined)


def is_clean(*texts) -> bool:
    """Проверяем каждое поле отдельно, не записывая его содержимое в журнал."""
    for value in texts:
        text = str(value).lower().replace("ё", "е")
        normalized = _norm(text)
        if any(word in normalized for word in _BLOCKED_WORDS):
            return False
        # Сравниваем целые слова: похожие имена не считаем нарушением.
        tokens = re.findall(r"[a-zа-я]+", text)
        tokens.extend(re.split(r"[0-9_\s-]+", text))
        tokens.append(text)
        for token in tokens:
            joined = re.sub(r"[^a-zа-я]", "", token)
            if joined in _VOCABULARY or _norm(token) in _VOCABULARY:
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
