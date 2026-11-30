"""Smoke-тест дашборда: регистрация и прогон всех страниц через streamlit.testing."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app" / "app.py"


def find_btn(at, label):
    return next(b for b in at.button if b.label == label)


def nav_radio(at):
    return next(r for r in at.radio if "Обзор" in list(r.options))


def pollutant_select(at):
    return next(s for s in at.selectbox if s.label == "Загрязняющее вещество")


at = AppTest.from_file(str(APP), default_timeout=60)
at.run()
assert not at.exception, f"Экран входа: {at.exception}"
print("Экран входа: ok")

uname = f"tester{int(time.time())}"
for key, val in [("reg_user", uname), ("reg_pass", "test123"), ("reg_pet", "Тестик")]:
    next(x for x in at.text_input if x.key == key).set_value(val)
find_btn(at, "Создать аккаунт").click()
at.run()
assert not at.exception, f"Регистрация: {at.exception}"
print("Регистрация: ok")

nav_radio(at).set_value("Обзор").run()
assert not at.exception, f"Обзор: {at.exception}"
print("Обзор: ok")

for page in ["Машина времени", "Динамика и сравнение", "Тамагочи и квиз",
             "Экопаспорт", "Помощь"]:
    nav_radio(at).set_value(page).run()
    assert not at.exception, f"{page}: {at.exception}"
    print(f"{page}: ok")

nav_radio(at).set_value("Обзор").run()
pollutant_select(at).set_value("CO").run()
assert not at.exception, f"CO: {at.exception}"
print("Переключение загрязнителя: ok")

# выход и повторный вход
find_btn(at, "Выйти").click()
at.run()
assert not at.exception, f"Выход: {at.exception}"
next(x for x in at.text_input if x.key == "login_user").set_value(uname)
next(x for x in at.text_input if x.key == "login_pass").set_value("test123")
find_btn(at, "Войти").click()
at.run()
assert not at.exception, f"Повторный вход: {at.exception}"
print("Выход и вход: ok")
print("SMOKE OK")
