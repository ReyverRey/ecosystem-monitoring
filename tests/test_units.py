"""Юнит-тесты: тамагочи (аккаунты, питомец, угадай год), экопаспорт, разбор значений."""
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))
sys.path.insert(0, str(ROOT / "src" / "features"))
sys.path.insert(0, str(ROOT / "src" / "clean"))

import tamagotchi as tg
from parse_belstat_a2 import parse_cell
from passport import build, score_with

U = f"unit{int(time.time() * 1000)}"


def test_parse_cell():
    assert parse_cell("150") == [(150.0, "", "")]
    assert parse_cell("…") == [(None, "", "")]
    v, z, n = parse_cell("13 (жилой район)")[0]
    assert v == 13.0 and z == "жилой район"
    assert len(parse_cell("1 (жилой район) 71 (пром. район)")) == 2
    v, _, n = parse_cell("16-21")[0]
    assert v == 18.5 and "диапазон" in n
    assert parse_cell("мкг/м3")[0][0] is None


def test_auth_and_pet():
    assert tg.register_user(U, "pass123", "Барсик", tg.AVATARS[0], "Брестская область") is True
    assert tg.register_user(U, "pass123", "Повтор", tg.AVATARS[0], "Брестская область") is False
    assert tg.authenticate(U, "pass123") is not None
    assert tg.authenticate(U, "неверный") is None
    prof = tg.get_profile(U)
    assert prof["pet_name"] == "Барсик" and prof["avatar"] == tg.AVATARS[0]
    tg.update_pet(U, "Мурка", tg.AVATARS[1])
    assert tg.get_profile(U)["pet_name"] == "Мурка"
    assert tg.get_profile(U)["avatar"] == tg.AVATARS[1]


def test_feed_and_reward():
    state = tg.feed(10, U)
    assert state["xp"] >= 10
    assert 0 <= state["satiety"] <= 100
    qid = f"unit-q-{time.time()}"
    assert tg.can_reward(qid, U) is True
    tg.record_answer(qid, True, U)
    assert tg.can_reward(qid, U) is False  # повторно в течение суток нельзя


def test_point_guess():
    res = tg.evaluate_point_guess(108.0, 100.0)   # 8 % — победа при пороге 10 %
    assert res["win"] is True and abs(res["error_pct"] - 8.0) < 1e-9
    res = tg.evaluate_point_guess(110.0, 100.0)   # ровно 10 % — победа
    assert res["win"] is True
    res = tg.evaluate_point_guess(112.0, 100.0)   # 12 % — мимо
    assert res["win"] is False
    g = tg.prepare_guess(rng=random.Random(1))
    assert g is not None
    assert g["hidden_year"] - 1 == g["prev_year"]
    assert g["hidden_year"] not in g["visible"]
    tg.record_point_guess(U, g["hidden_year"], g["prev"], g["actual"], 1.0, True)
    stats = tg.guess_stats(U)
    assert stats["attempts"] >= 1 and stats["wins"] >= 1


def test_passport_index():
    df = build()
    assert len(df) == 7
    scen = score_with(df, {"air": 1, "water": 1, "waste": 1}, {"waste": 1.5})
    base = score_with(df, {"air": 1, "water": 1, "waste": 1})
    merged = scen.merge(base, on="region", suffixes=("_s", "_b"))
    assert (merged["index_s"] <= merged["index_b"] + 1e-9).all()


def test_moderation():
    import moderation as mod
    # чистые значения проходят
    for good in ("Хлеб", "Глеб", "тебе", "Команда", "Пушок", "user123", "Сукно",
                 "Мила", "Людмила", "Анна", "Тучка", "Sasha", "Bob"):
        assert mod.is_clean(good) is True, good
    # Проверяем регистр, разделители, повторы и похожие буквы.
    for bad in ("дурак", "балбес", "Д.У.Р.А.К",
                "бааалбес", "дyрaк", "б-а-л-б-е-с"):
        assert not mod.is_clean(bad), bad
    for check in (mod.check_username, mod.check_password, mod.check_pet_name):
        ok, msg = check("балбес")
        assert not ok and "недопустимые" in msg and "балбес" not in msg
    ok, msg = mod.check_username("ab")
    assert ok is False and msg
    ok, _ = mod.check_username("tester_ok")
    assert ok is True
    # Проверка перед записью в базу данных.
    try:
        tg.register_user(f"bad{int(time.time() * 1000)}", "pass123", "дурак",
                         tg.AVATARS[0], "Брестская область")
    except ValueError:
        pass
    else:
        raise AssertionError("register_user пропустил грубое имя питомца")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print(f"{name}: ok")
    print("UNITS OK")
