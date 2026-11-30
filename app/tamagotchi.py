"""Тамагочи — «хранитель региона»: пользователи, питомцы, квиз, режим «угадай год».

Регистрация: каждый пользователь создаёт аккаунт и своего питомца (имя, аватар, регион).
Состояние хранится в SQLite (app/tamagotchi.db): профиль, опыт, время последнего
кормления, история ответов и догадок. Сытость вычисляется по времени последнего
кормления при открытии страницы (фоновых процессов нет). Питомец не умирает:
при голоде грустит. Здоровье зависит от индекса экопаспорта региона питомца.

Награда едой:
- верный ответ в квизе (+10 опыта; один вопрос не даёт награду повторно в течение суток);
- режим «угадай год»: пользователь ставит точку (своё значение за скрытый год);
  при отклонении не более 10 % засчитывается победа (+15 опыта).
"""
import hashlib
import random
import secrets
import sqlite3
import time
from pathlib import Path

import pandas as pd
import yaml

import moderation

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "app" / "tamagotchi.db"
QUESTIONS_PATH = ROOT / "app" / "questions.yaml"
AIR_PATH = ROOT / "data" / "processed" / "air_belstat_tidy.csv"

HUNGER_FULL_SECONDS = 8 * 3600
REWARD_REPEAT_SECONDS = 24 * 3600
AVATARS = ["🐱", "🐶", "🦊", "🐼", "🐨", "🦁", "🐸", "🦉", "🐧", "🐢"]


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY, password_hash TEXT NOT NULL, salt TEXT NOT NULL,
        pet_name TEXT NOT NULL, avatar TEXT NOT NULL, region TEXT NOT NULL,
        created_ts REAL NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS state (
        user TEXT PRIMARY KEY, xp INTEGER NOT NULL DEFAULT 0, last_feed_ts REAL NOT NULL)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS answers (
        user TEXT, question_id TEXT, ts REAL, correct INTEGER)""")
    conn.execute("""CREATE TABLE IF NOT EXISTS guesses (
        user TEXT, year INTEGER, guess_value REAL, actual_value REAL,
        error_pct REAL, win INTEGER, ts REAL)""")
    cols = [r[1] for r in conn.execute("PRAGMA table_info(guesses)").fetchall()]
    if "guess_value" not in cols:  # миграция со старой схемы
        conn.execute("DROP TABLE guesses")
        conn.execute("""CREATE TABLE guesses (
            user TEXT, year INTEGER, guess_value REAL, actual_value REAL,
            error_pct REAL, win INTEGER, ts REAL)""")
    conn.commit()
    return conn


# ---------- регистрация и вход ----------
def register_user(username, password, pet_name, avatar, region):
    ok, msg = moderation.check_registration(username, password, pet_name)
    if not ok:
        raise ValueError(msg)
    conn = _conn()
    if conn.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
        conn.close()
        return False
    salt = secrets.token_hex(8)
    pw_hash = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
    conn.execute("INSERT INTO users (username, password_hash, salt, pet_name, avatar, region, created_ts)"
                 " VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (username, pw_hash, salt, pet_name, avatar, region, time.time()))
    conn.execute("INSERT INTO state (user, xp, last_feed_ts) VALUES (?, 0, ?)",
                 (username, time.time()))
    conn.commit()
    conn.close()
    return True


def authenticate(username, password):
    conn = _conn()
    row = conn.execute("SELECT username, password_hash, salt FROM users WHERE username=?",
                       (username,)).fetchone()
    conn.close()
    if row is None:
        return None
    _, pw_hash, salt = row
    if hashlib.sha256((salt + password).encode("utf-8")).hexdigest() == pw_hash:
        return {"username": username}
    return None


def get_profile(username):
    conn = _conn()
    row = conn.execute("SELECT username, pet_name, avatar, region FROM users WHERE username=?",
                       (username,)).fetchone()
    conn.close()
    if row is None:
        return None
    return {"username": row[0], "pet_name": row[1], "avatar": row[2], "region": row[3]}


def update_pet(username, pet_name, avatar):
    ok, msg = moderation.check_pet_name(pet_name)
    if not ok:
        raise ValueError(msg)
    conn = _conn()
    conn.execute("UPDATE users SET pet_name=?, avatar=? WHERE username=?",
                 (pet_name, avatar, username))
    conn.commit()
    conn.close()


# ---------- состояние питомца ----------
def get_state(user):
    conn = _conn()
    row = conn.execute("SELECT xp, last_feed_ts FROM state WHERE user=?", (user,)).fetchone()
    if row is None:
        conn.execute("INSERT INTO state (user, xp, last_feed_ts) VALUES (?, 0, ?)",
                     (user, time.time()))
        conn.commit()
        row = (0, time.time())
    conn.close()
    xp, last_feed_ts = row
    satiety = max(0.0, 100.0 * (1 - (time.time() - last_feed_ts) / HUNGER_FULL_SECONDS))
    return {"xp": xp, "level": xp // 100 + 1, "satiety": satiety}


def feed(amount, user):
    conn = _conn()
    conn.execute("UPDATE state SET xp = xp + ?, last_feed_ts = ? WHERE user=?",
                 (amount, time.time(), user))
    conn.commit()
    conn.close()
    return get_state(user)


def can_reward(question_id, user):
    conn = _conn()
    row = conn.execute(
        "SELECT MAX(ts) FROM answers WHERE user=? AND question_id=? AND correct=1",
        (user, question_id)).fetchone()
    conn.close()
    return row[0] is None or (time.time() - row[0]) > REWARD_REPEAT_SECONDS


def record_answer(question_id, correct, user):
    conn = _conn()
    conn.execute("INSERT INTO answers (user, question_id, ts, correct) VALUES (?, ?, ?, ?)",
                 (user, question_id, time.time(), int(correct)))
    conn.commit()
    conn.close()


# ---------- режим «угадай год» ----------
def record_point_guess(user, year, guess_value, actual_value, error_pct, win):
    conn = _conn()
    conn.execute("INSERT INTO guesses (user, year, guess_value, actual_value, error_pct, win, ts)"
                 " VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (user, year, guess_value, actual_value, error_pct, int(win), time.time()))
    conn.commit()
    conn.close()


def guess_stats(user):
    conn = _conn()
    rows = conn.execute("SELECT error_pct, win FROM guesses WHERE user=?", (user,)).fetchall()
    conn.close()
    errs = [r[0] for r in rows]
    wins = sum(1 for r in rows if r[1] == 1)
    return {"attempts": len(errs), "wins": wins,
            "best_error_pct": min(errs) if errs else None}


def evaluate_point_guess(guess_value, actual_value, tol_pct=10.0):
    """Победа — при отклонении не более tol_pct процентов от факта."""
    if actual_value == 0:
        error_pct = 0.0 if guess_value == 0 else 100.0
    else:
        error_pct = abs(guess_value - actual_value) / abs(actual_value) * 100
    return {"win": error_pct <= tol_pct, "error_pct": error_pct}


def prepare_guess(pol="CO", city=None, rng=None):
    """Прячет один год: возвращает данные ряда с дырой и факт для сверки."""
    rng = rng or random.Random()
    df = pd.read_csv(AIR_PATH)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    conc = (df[df["indicator"].str.startswith("Среднегодовая концентрация")]
            .groupby(["city", "pollutant", "year"], as_index=False)["value"].mean()
            .dropna(subset=["value"]))
    sub = conc[conc["pollutant"] == pol]
    if city:
        sub = sub[sub["city"] == city]
    else:
        cities = sorted(sub["city"].unique())
        city = rng.choice(cities)
        sub = sub[sub["city"] == city]
    s = sub.set_index("year")["value"].sort_index()
    candidates = [y for y in s.index if y - 1 in s.index]
    if not candidates:
        return None
    hidden = rng.choice(candidates)
    prev = float(s.loc[hidden - 1])
    actual = float(s.loc[hidden])
    return {"city": city, "pollutant": pol, "hidden_year": hidden,
            "prev_year": hidden - 1, "prev": prev, "actual": actual,
            "visible": {int(y): float(v) for y, v in s.items() if y != hidden}}


# ---------- настроение ----------
def mood(satiety, health):
    if satiety < 25:
        return "🥺 Грустит — хочет есть"
    if health is None:
        return "🙂 Нормально"
    if health >= 66:
        return "😊 Бодр"
    if health >= 33:
        return "😐 Нормально"
    return "😷 Кашляет — воздух в регионе плохой"


# ---------- вопросы квиза ----------
def load_questions():
    manual = yaml.safe_load(QUESTIONS_PATH.read_text(encoding="utf-8"))
    for q in manual:
        q["source"] = "Ручной банк"
    return manual + generate_dataset_questions()


def generate_dataset_questions():
    """Вопросы, генерируемые из набора данных (детерминированно)."""
    df = pd.read_csv(AIR_PATH)
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    conc = (df[df["indicator"].str.startswith("Среднегодовая концентрация")]
            .groupby(["city", "pollutant", "year"], as_index=False)["value"].mean()
            .dropna(subset=["value"]))
    rng = random.Random(2026)
    questions = []
    gid = 1
    for pol in ["CO", "NO2", "PM10"]:
        sub = conc[conc["pollutant"] == pol]
        if sub.empty:
            continue
        years = sorted(sub["year"].unique())
        y0, y1 = years[0], years[-1]
        nat = sub.groupby("year")["value"].mean()
        peak = int(nat.idxmax())
        distract_years = rng.sample([y for y in years if y != peak], k=3)
        options = [str(peak)] + [str(y) for y in distract_years]
        rng.shuffle(options)
        questions.append({
            "id": f"g{gid:02d}", "category": "из данных", "source": "Генерация из набора данных",
            "question": f"В каком году средняя концентрация {pol} по городам была самой "
                        f"высокой в период {y0}–{y1}?",
            "options": options, "answer": options.index(str(peak))})
        gid += 1
        piv = sub[sub["year"].isin([y0, y1])].pivot(index="city", columns="year", values="value")
        piv = piv.dropna()
        if len(piv) >= 4 and y1 in piv.columns and y0 in piv.columns:
            delta = (piv[y1] - piv[y0]).sort_values(ascending=False)
            top_city = delta.index[0]
            distract = rng.sample([c for c in delta.index if c != top_city], k=3)
            options = [top_city] + distract
            rng.shuffle(options)
            questions.append({
                "id": f"g{gid:02d}", "category": "из данных", "source": "Генерация из набора данных",
                "question": f"В каком городе концентрация {pol} выросла сильнее всего "
                            f"с {y0} по {y1} год?",
                "options": options, "answer": options.index(top_city)})
            gid += 1
    return questions
