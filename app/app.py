"""Дашборд «Мониторинг экосистемы»: качество воздуха по городам Беларуси.

Запуск:  streamlit run app/app.py
Страницы: Обзор, Машина времени, Динамика и сравнение, Тамагочи и квиз, Экопаспорт, Помощь.
Данные локальные (офлайн, без внешних API). У каждого пользователя аккаунт
и свой питомец: имя, аватар, регион выбираются при регистрации.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"

st.set_page_config(page_title="Мониторинг экосистемы", page_icon="🌿", layout="wide")

sys.path.insert(0, str(ROOT / "src" / "features"))
sys.path.insert(0, str(ROOT / "app"))
import tamagotchi as tg
import moderation  # noqa: E402
from passport import build as build_passport  # noqa: E402

# прячем служебные плашки карт
st.markdown(
    "<style>.maplibregl-ctrl-attrib,.mapboxgl-ctrl-attrib,"
    ".leaflet-control-attribution{display:none !important}</style>",
    unsafe_allow_html=True)

CHART_CONFIG = {"displayModeBar": False}

CITY_COORDS = {
    "Минск": (53.90, 27.57), "Гомель": (52.43, 30.98), "Могилев": (53.91, 30.34),
    "Брест": (52.10, 23.69), "Витебск": (55.19, 30.20), "Гродно": (53.68, 23.83),
    "Бобруйск": (53.13, 29.23), "Новополоцк": (55.53, 28.66), "Орша": (54.51, 30.42),
    "Пинск": (52.11, 26.10), "Полоцк": (55.49, 28.77), "Светлогорск": (52.63, 29.73),
}
POLLUTANT_LABELS = {"CO": "Оксид углерода (CO)", "NO2": "Диоксид азота (NO₂)",
                    "SO2": "Диоксид серы (SO₂)", "PM10": "Твёрдые частицы PM₁₀",
                    "O3": "Озон (O₃)"}


@st.cache_data
def load_air():
    df = pd.read_csv(PROC / "air_belstat_tidy.csv")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    conc = df[df["indicator"].str.startswith("Среднегодовая концентрация")]
    conc = conc.groupby(["city", "pollutant", "year"], as_index=False)["value"].mean()
    conc = conc.dropna(subset=["value"])
    conc["lat"] = conc["city"].map(lambda c: CITY_COORDS.get(c, (np.nan, np.nan))[0])
    conc["lon"] = conc["city"].map(lambda c: CITY_COORDS.get(c, (np.nan, np.nan))[1])
    return conc


air = load_air()
passport_df = build_passport()
REGIONS = passport_df["region"].tolist()


# ==================== РЕГИСТРАЦИЯ И ВХОД ====================
def auth_screen():
    st.title("Мониторинг качества воздуха по городам Беларуси")
    st.markdown("Войдите в аккаунт или создайте новый — у каждого пользователя "
                "есть свой питомец-хранитель региона.")
    tab_login, tab_reg = st.tabs(["Вход", "Регистрация"])
    with tab_login:
        u = st.text_input("Имя пользователя", key="login_user")
        p = st.text_input("Пароль", type="password", key="login_pass")
        if st.button("Войти"):
            prof = tg.authenticate(u.strip(), p)
            if prof:
                st.session_state["user"] = prof
                st.rerun()
            else:
                st.error("Неверное имя пользователя или пароль")
    with tab_reg:
        u2 = st.text_input("Имя пользователя", key="reg_user")
        p2 = st.text_input("Пароль", type="password", key="reg_pass")
        pet = st.text_input("Имя питомца", key="reg_pet", value="Пушок")
        av = st.selectbox("Аватар питомца", tg.AVATARS, key="reg_avatar")
        reg = st.selectbox("Регион питомца", REGIONS, key="reg_region")
        if st.button("Создать аккаунт"):
            ok, msg = moderation.check_registration((u2 or "").strip(), p2 or "",
                                                    (pet or "").strip() or "Пушок")
            if not ok:
                st.error(msg)
            elif tg.register_user(u2.strip(), p2, pet.strip() or "Пушок", av, reg):
                st.session_state["user"] = tg.authenticate(u2.strip(), p2)
                st.rerun()
            else:
                st.error("Такой пользователь уже существует")


if "user" not in st.session_state:
    auth_screen()
    st.stop()

user = st.session_state["user"]
profile = tg.get_profile(user["username"])

# ==================== БОКОВАЯ ПАНЕЛЬ: ПИТОМЕЦ ====================
st.sidebar.markdown(f"## {profile['avatar']} {profile['pet_name']}")
st.sidebar.caption(f"Регион: {profile['region']}")
pet_state = tg.get_state(user["username"])
st.sidebar.markdown(f"**Уровень {pet_state['level']}** · опыт: {pet_state['xp']}")
st.sidebar.progress(int(pet_state["satiety"]),
                    text=f"Сытость: {pet_state['satiety']:.0f}/100")
health = passport_df.loc[passport_df["region"] == profile["region"],
                         "index_equal_weights"].iloc[0]
health = None if pd.isna(health) else float(health)
if health is not None:
    st.sidebar.progress(int(health), text=f"Здоровье: {health:.0f}/100")
st.sidebar.caption(tg.mood(pet_state["satiety"], health))

with st.sidebar.expander("Настроить питомца"):
    new_name = st.text_input("Имя питомца", value=profile["pet_name"], key="pet_name_input")
    av_index = tg.AVATARS.index(profile["avatar"]) if profile["avatar"] in tg.AVATARS else 0
    new_av = st.selectbox("Аватар", tg.AVATARS, index=av_index, key="pet_avatar_input")
    if st.button("Сохранить"):
        name2 = (new_name or "").strip() or profile["pet_name"]
        ok, msg = moderation.check_pet_name(name2)
        if not ok:
            st.error(msg)
        else:
            tg.update_pet(user["username"], name2, new_av)
            st.rerun()
if st.sidebar.button("Выйти"):
    st.session_state.pop("user")
    st.rerun()
st.sidebar.divider()

# ==================== НАВИГАЦИЯ ====================
st.title("Мониторинг качества воздуха по городам Беларуси")
page = st.sidebar.radio("Навигация", ["Обзор", "Машина времени", "Динамика и сравнение",
                                      "Тамагочи и квиз", "Экопаспорт", "Помощь"])
pol = st.sidebar.selectbox("Загрязняющее вещество", sorted(air["pollutant"].unique()),
                           format_func=lambda p: POLLUTANT_LABELS.get(p, p))

if page == "Обзор":
    st.markdown("**Обзор** — карта Беларуси с городами за выбранный год: чем ярче "
                "и крупнее точка, тем выше концентрация выбранного вещества. "
                "Здесь видно общую картину года и то, какие города выделяются "
                "на фоне остальных.")
    year = st.slider("Год", int(air["year"].min()), int(air["year"].max()),
                     int(air["year"].max()))
    sub = air[(air["pollutant"] == pol) & (air["year"] == year)]
    if sub.empty:
        st.warning(f"За {year} год данных по выбранному веществу нет")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Городов с данными", len(sub))
        c2.metric("Среднее по городам", f"{sub['value'].mean():.1f}")
        worst = sub.loc[sub["value"].idxmax()]
        c3.metric("Максимум", f"{worst['value']:.1f} ({worst['city']})")
        fig = px.scatter_map(sub, lat="lat", lon="lon", color="value", size="value",
                             size_max=28, hover_name="city",
                             hover_data={"value": ":.1f", "lat": False, "lon": False},
                             color_continuous_scale="RdYlGn_r", zoom=4.6,
                             center={"lat": 53.5, "lon": 28.0}, map_style="open-street-map",
                             labels={"value": "Концентрация"},
                             title=f"{POLLUTANT_LABELS[pol]}, {year} год")
        fig.update_layout(height=560, margin=dict(l=0, r=0))
        st.plotly_chart(fig, width='stretch', config=CHART_CONFIG)

elif page == "Машина времени":
    st.markdown("**Машина времени** — карта во времени. Нажмите воспроизведение "
                "под картой — и точки будут меняться от года к году: видно, где "
                "загрязнение снижалось, а где росло.")
    sub = air[air["pollutant"] == pol]
    fig = px.scatter_map(sub, lat="lat", lon="lon", color="value", size="value",
                         size_max=28, animation_frame="year", hover_name="city",
                         color_continuous_scale="RdYlGn_r", zoom=4.6,
                         center={"lat": 53.5, "lon": 28.0}, map_style="open-street-map",
                         range_color=[sub["value"].min(), sub["value"].max()],
                         labels={"value": "Концентрация"},
                         title=f"Динамика по годам: {POLLUTANT_LABELS[pol]}")
    fig.update_layout(height=620, margin=dict(l=0, r=0))
    st.plotly_chart(fig, width='stretch', config=CHART_CONFIG)

elif page == "Динамика и сравнение":
    st.markdown("**Динамика и сравнение** — численная история городов. Выберите "
                "города и период: сверху появятся графики по годам, а таблица "
                "ниже покажет средний, минимальный и максимальный уровни "
                "и число лет наблюдений по каждому городу.")
    cities = st.multiselect("Города", sorted(air["city"].unique()),
                            default=sorted(air["city"].unique())[:6])
    y0, y1 = st.select_slider("Период", options=sorted(air["year"].unique()),
                              value=(int(air["year"].min()), int(air["year"].max())))
    sub = air[(air["pollutant"] == pol) & (air["city"].isin(cities))
              & (air["year"].between(y0, y1))]
    st.plotly_chart(px.line(sub, x="year", y="value", color="city", markers=True,
                            labels={"year": "Год", "value": "Концентрация",
                                    "city": "Город"},
                            title=f"{POLLUTANT_LABELS[pol]}, {y0}–{y1}"),
                    width='stretch', config=CHART_CONFIG)
    rank = (sub.groupby("city")["value"].agg(["mean", "min", "max", "count"])
            .reset_index()
            .rename(columns={"city": "Город", "mean": "Среднее", "min": "Минимум",
                             "max": "Максимум", "count": "Лет данных"})
            .sort_values("Среднее", ascending=False))
    st.subheader("Рейтинг городов по среднему уровню")
    st.dataframe(rank.round(1), width='stretch', hide_index=True)

elif page == "Тамагочи и квиз":
    import random

    st.header(f"{profile['avatar']} {profile['pet_name']} и квиз")
    st.markdown("**Тамагочи и квиз** — игровая страница для изучения экологии. "
                "В режиме «Квиз» отвечайте на вопросы о загрязнителях, нормативах "
                "и метеорологии: правильный ответ — порция еды для питомца "
                "(за один вопрос награда даётся не чаще раза в сутки). "
                "В режиме «Угадай год» нужно восстановить скрытое значение ряда.")
    questions = tg.load_questions()
    mode = st.radio("Режим", ["Квиз", "Угадай год"], horizontal=True)

    if mode == "Квиз":
        cats = ["Все"] + sorted({q["category"] for q in questions})
        cat = st.selectbox("Категория", cats)
        pool = questions if cat == "Все" else [q for q in questions if q["category"] == cat]
        qid = st.session_state.get("quiz_qid")
        if qid is None or not any(q["id"] == qid for q in pool):
            qid = random.choice(pool)["id"]
            st.session_state.quiz_qid = qid
        q = next(q for q in questions if q["id"] == qid)
        st.subheader(q["question"])
        choice = st.radio("Вариант ответа", q["options"], key=f"opt_{qid}")
        if st.session_state.get("quiz_feedback_qid") == qid:
            st.info(st.session_state.quiz_feedback)
            if st.button("Следующий вопрос"):
                st.session_state.pop("quiz_qid", None)
                st.session_state.pop("quiz_feedback_qid", None)
                st.rerun()
        elif st.button("Ответить"):
            correct = choice == q["options"][q["answer"]]
            rewarded_before = tg.can_reward(q["id"], user["username"])
            tg.record_answer(q["id"], correct, user["username"])
            if correct and rewarded_before:
                tg.feed(10, user["username"])
                msg = "Верно! Питомец получил порцию еды (+10 опыта)."
            elif correct:
                msg = "Верно! Но за этот вопрос награда уже была в течение суток."
            else:
                msg = "Неверно. Попробуйте другой вопрос."
            st.session_state.quiz_feedback = msg
            st.session_state.quiz_feedback_qid = qid
            st.rerun()

    else:  # Угадай год
        if "guess" not in st.session_state or st.session_state.get("guess_done"):
            st.session_state.guess = tg.prepare_guess(rng=random.Random())
            st.session_state.guess_done = False
        g = st.session_state.guess
        if g is None:
            st.warning("Недостаточно данных для режима.")
        else:
            label = POLLUTANT_LABELS.get(g["pollutant"], g["pollutant"])
            st.subheader(f"Каким было значение в {g['hidden_year']} году?")
            st.markdown(f"**{g['city']}, {label}** · значение {g['prev_year']} "
                        f"года: {g['prev']:.1f}")
            max_val = max(g["visible"].values())
            guess_val = st.slider("Ваше значение за скрытый год",
                                  min_value=0.0, max_value=float(max_val) * 2,
                                  value=float(g["prev"]), step=1.0,
                                  disabled=st.session_state.guess_done)
            fig = go.Figure()
            ys = sorted(g["visible"])
            fig.add_trace(go.Scatter(x=ys, y=[g["visible"][y] for y in ys],
                                     mode="lines+markers", name="Наблюдения"))
            if st.session_state.guess_done:
                fig.add_trace(go.Scatter(x=[g["hidden_year"]], y=[g["actual"]],
                                         mode="markers", marker=dict(size=12),
                                         name="Факт"))
                fig.add_trace(go.Scatter(x=[g["hidden_year"]], y=[guess_val],
                                         mode="markers", marker=dict(size=12),
                                         name="Ваша точка"))
            fig.update_layout(height=380,
                              xaxis_title="Год", yaxis_title="Концентрация",
                              legend_title="")
            st.plotly_chart(fig, width='stretch', config=CHART_CONFIG)

            if not st.session_state.guess_done:
                if st.button("Проверить"):
                    res = tg.evaluate_point_guess(guess_val, g["actual"])
                    tg.record_point_guess(user["username"], g["hidden_year"],
                                          guess_val, g["actual"],
                                          res["error_pct"], res["win"])
                    if res["win"]:
                        tg.feed(15, user["username"])
                    st.session_state.guess_done = True
                    st.session_state.guess_result = res
                    st.session_state.guess_val = guess_val
                    st.rerun()
            else:
                res = st.session_state.guess_result
                st.markdown(f"**Ваше значение:** {st.session_state.guess_val:.1f} · "
                            f"**Факт:** {g['actual']:.1f} · "
                            f"**Отклонение:** {res['error_pct']:.1f} %")
                if res["win"]:
                    st.success("Победа! Отклонение не больше 10 % — питомец получает "
                               "+15 опыта.")
                else:
                    st.error("Мимо — отклонение больше 10 %. Попробуйте ещё раз.")
                if st.button("Ещё раз"):
                    st.session_state.guess_done = False
                    st.session_state.pop("guess", None)
                    st.rerun()
            stats = tg.guess_stats(user["username"])
            if stats["attempts"]:
                st.markdown("---")
                best = ("—" if stats["best_error_pct"] is None
                        else f"{stats['best_error_pct']:.1f} %")
                st.markdown(f"**Попыток:** {stats['attempts']} · "
                            f"**Побед:** {stats['wins']} · "
                            f"**Лучшее отклонение:** {best}")

elif page == "Экопаспорт":
    import io

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    st.header("Экопаспорт региона")
    st.markdown("**Экопаспорт** — сводная карточка экологического состояния региона. "
                "Она объединяет три показателя: состояние **воздуха** (концентрации "
                "относительно нормативов), **воды** (объём сброса сточных вод) и "
                "**отходов** (образование отходов производства). Все показатели "
                "приведены к единой шкале от 0 до 100, где 100 — лучшее значение "
                "среди регионов. Экопаспорт нужен, чтобы быстро сравнить регионы "
                "между собой, увидеть сильные и слабые стороны каждого и оценить, "
                "как улучшение одного из показателей повлияет на общую картину.")
    region = st.selectbox("Регион", REGIONS)
    c1, c2, c3 = st.columns(3)
    w_air = c1.slider("Вес блока «Воздух»", 0, 100, 33)
    w_water = c2.slider("Вес блока «Вода»", 0, 100, 33)
    w_waste = c3.slider("Вес блока «Отходы»", 0, 100, 33)
    weights = {"air": w_air, "water": w_water, "waste": w_waste}

    st.markdown("**Режим «Что если»** — измените показатели, и индекс пересчитается. "
                "Это сценарная оценка для размышлений.")
    s1, s2, s3 = st.columns(3)
    m_air = s1.slider("Воздух: изменение, %", -50, 50, 0)
    m_water = s2.slider("Вода: изменение, %", -50, 50, 0)
    m_waste = s3.slider("Отходы: изменение, %", -50, 50, 0)
    multipliers = {"air": 1 + m_air / 100, "water": 1 + m_water / 100,
                   "waste": 1 + m_waste / 100}

    from passport import score_with

    scen = score_with(passport_df, weights, multipliers)
    baseline = score_with(passport_df, weights)
    row_s = scen[scen["region"] == region].iloc[0]
    row_b = baseline[baseline["region"] == region].iloc[0]

    k1, k2 = st.columns(2)
    k1.metric("Индекс региона — сценарий", f"{row_s['index']:.1f}")
    k2.metric("Индекс региона — сейчас", f"{row_b['index']:.1f}")

    labels = ["Воздух", "Вода", "Отходы"]
    vals_s = [row_s["air_score"], row_s["water_score"], row_s["waste_score"]]
    vals_b = [row_b["air_score"], row_b["water_score"], row_b["waste_score"]]
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=vals_b + [vals_b[0]], theta=labels + [labels[0]],
                                  name="Сейчас", line=dict(dash="dash")))
    fig.add_trace(go.Scatterpolar(r=vals_s + [vals_s[0]], theta=labels + [labels[0]],
                                  name="Сценарий", fill="toself"))
    fig.update_layout(height=480, polar=dict(radialaxis=dict(range=[0, 100])),
                      title=f"Профиль региона: {region}")
    st.plotly_chart(fig, width='stretch', config=CHART_CONFIG)

    st.subheader("Рейтинг регионов")
    rating = (scen.rename(columns={"region": "Регион", "air_score": "Воздух",
                                   "water_score": "Вода", "waste_score": "Отходы",
                                   "index": "Индекс"})
              [["Регион", "Воздух", "Вода", "Отходы", "Индекс"]]
              .sort_values("Индекс", ascending=False))
    disp = rating.round(1).copy()
    disp["Воздух"] = disp["Воздух"].fillna("—")
    st.dataframe(disp, width='stretch', hide_index=True)

    fig_m = plt.figure(figsize=(6, 6))
    ax = fig_m.add_subplot(111, polar=True)
    ang = [0, 2 * 3.14159265 / 3, 4 * 3.14159265 / 3, 0]
    ax.plot(ang, vals_b + [vals_b[0]], "--", label="Сейчас")
    ax.plot(ang, vals_s + [vals_s[0]], "-", label="Сценарий")
    ax.fill(ang, vals_s + [vals_s[0]], alpha=0.2)
    ax.set_xticks(ang[:-1])
    ax.set_xticklabels(labels)
    ax.set_ylim(0, 100)
    ax.set_title(f"Экопаспорт: {region}")
    ax.legend(loc="lower right", fontsize=8)
    buf = io.BytesIO()
    fig_m.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig_m)
    st.download_button("Скачать карточку региона", buf.getvalue(),
                       file_name=f"ecopassport_{region}.png", mime="image/png")

else:  # Помощь
    st.header("Помощь")
    st.markdown("""
**Что это за приложение**

«Мониторинг экосистемы» — приложение для изучения качества воздуха в городах
Беларуси. Оно показывает, каким был воздух в разные годы, помогает сравнить
города и регионы, а также узнать много нового об экологии с помощью квиза
и питомца-хранителя.

**Как пользоваться**

Создайте аккаунт (имя пользователя, пароль) и заведите питомца: придумайте ему
имя, выберите аватар и регион. Питомец живёт в боковой панели: его сытость
пополняется за верные ответы, а здоровье зависит от состояния выбранного региона.
Питомца можно переименовать и сменить ему аватар в блоке «Настроить питомца».

**Вкладки**

- **Обзор** — карта Беларуси: города окрашены по уровню загрязнения за выбранный
  год. Чем ярче цвет, тем выше концентрация.
- **Машина времени** — анимация карты: нажмите воспроизведение и смотрите,
  как менялась картина загрязнения из года в год.
- **Динамика и сравнение** — графики по выбранным городам за любой период
  и рейтинг городов по среднему уровню загрязнения.
- **Тамагочи и квиз** — два режима. В квизе отвечайте на вопросы об экологии
  и кормите питомца. В режиме «Угадай год» спрячется одно значение ряда —
  поставьте свою точку на графике; если отклонение не больше 10 %, это победа.
- **Экопаспорт** — сводная карточка состояния региона по трём блокам: воздух,
  вода, отходы. Регионы можно сравнивать между собой и проигрывать сценарии
  улучшений в режиме «Что если».
- **Помощь** — эта страница.

**Правила квиза**

За каждый верный ответ питомец получает порцию еды. За один и тот же вопрос
награда начисляется не чаще одного раза в сутки. Вопросы бывают двух видов:
составленные вручную и сгенерированные из данных наблюдений.
""")
