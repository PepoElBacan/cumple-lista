"""Lista del cumpleaños: cada invitado pone su nombre y se anota con lo que lleva.

Vista de invitados:  la URL de la app.
Panel de organización:  la misma URL terminada en ?admin=1 (pide contraseña).
Datos en Supabase; para probar sin Supabase, define la variable de entorno CUMPLE_DEMO=1.
"""
import hmac
import html
import os
import random
import time
from datetime import datetime, timezone

import streamlit as st

st.set_page_config(
    page_title="Lista del Cumple",
    page_icon="🎉",
    layout="centered",
    initial_sidebar_state="collapsed",
)

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root { --bg:#F9F6F0; --ink:#3E362E; --muted:#7A6F62; --line:#E6E2D6; --line2:#D6CFC4; --accent:#612B08; --accent2:#4A2106; --amber:#D9A05B; --soft:#F4EFE6; --ok:#2E6B3F; }
html, body, [class*="css"], .stApp { font-family: 'Plus Jakarta Sans', sans-serif; color: var(--ink); }
.stApp { background: var(--bg); }
#MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 760px; padding-top: 2.2rem; padding-bottom: 4rem; }

.hero { text-align: center; padding: .5rem 0 .25rem; }
.hero .big { font-size: 3.4rem; line-height: 1.1; }
.hero h1 { font-size: 1.9rem; font-weight: 800; letter-spacing: -.5px; margin: .2rem 0 .3rem; padding: 0; }
.hero p { color: var(--muted); margin: 0 auto; max-width: 46ch; }
hr { border-color: var(--line) !important; margin: 1.2rem 0 !important; }

.alert { background: var(--soft); border-left: 4px solid var(--amber); border-radius: 0 8px 8px 0; padding: .7rem .9rem; font-size: .92rem; margin-bottom: .8rem; }
.mine { background: var(--soft); border-radius: 12px; padding: .8rem 1rem; margin: .4rem 0 1rem; }
.mine b { font-size: .95rem; }
.tag { display: inline-block; background: #fff; border: 1px solid var(--line); border-radius: 999px; padding: 2px 11px; font-size: .86rem; font-weight: 600; margin: 6px 6px 0 0; }

.card-top { text-align: center; }
.card-top .emoji { font-size: 3rem; line-height: 1.15; }
.card-top .name { font-weight: 700; font-size: 1.05rem; overflow-wrap: anywhere; }
.card-top .status { font-size: .85rem; font-weight: 500; color: #ABA196; }
.card-top .status b { font-weight: 800; color: #8F5B24; }
.card-top .status.ok { color: var(--ok); font-weight: 600; }
.card-top .own { font-size: .82rem; font-weight: 700; color: var(--accent); }
.bar { height: 6px; background: var(--line); border-radius: 99px; overflow: hidden; margin: .35rem 0 .2rem; }
.bar > i { display: block; height: 100%; background: var(--amber); border-radius: 99px; transition: width .4s ease; }
.bar.full > i { background: var(--ok); }

div[data-testid="stVerticalBlockBorderWrapper"] { border-color: var(--line); border-radius: 12px; background: #fff; box-shadow: 0 1px 4px rgba(62,54,46,.05); }
div[data-testid="stElementContainer"], div[data-testid="element-container"] { width: 100% !important; }
.stButton, div[data-testid="stButton"] { width: 100% !important; }
.stButton > button { width: 100% !important; min-height: 44px; border-radius: 8px; border: 1px solid var(--line2); background: #fff; color: var(--ink); font-weight: 600; transition: all .2s; }
.stButton > button:hover { border-color: var(--accent); color: var(--accent); }
.stButton > button:active { transform: scale(.97); }
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] { background: var(--accent); color: #fff; border-color: var(--accent); border-radius: 12px; box-shadow: 0 4px 12px rgba(97,43,8,.2); }
.stButton > button[kind="primary"]:hover, .stButton > button[data-testid="stBaseButton-primary"]:hover { background: var(--accent2); color: #fff; box-shadow: 0 6px 16px rgba(97,43,8,.3); }
div[data-testid="stFormSubmitButton"] > button { min-height: 44px; border-radius: 8px; font-weight: 600; }
input { border-radius: 8px !important; }
div[data-baseweb="input"]:focus-within, div[data-baseweb="base-input"]:focus-within { border-color: var(--accent) !important; box-shadow: 0 0 0 2px rgba(97,43,8,.12); }
div[data-testid="stNumberInput"] button { display: none; }  /* Streamlit los esconde en pantallas angostas; usamos − y + propios */
div[class*="st-key-dn_"] button, div[class*="st-key-up_"] button { min-height: 36px !important; font-size: 1.2rem !important; font-weight: 700; padding: 0 !important; }

/* tarjetas de una fila con el mismo alto: nombre arriba, barra, cantidad y botón alineados abajo */
div[data-testid="stHorizontalBlock"]:has(.card-top) { align-items: stretch !important; }
div[data-testid="stColumn"]:has(.card-top) > div, div[data-testid="stColumn"]:has(.card-top) > div > div[data-testid="stLayoutWrapper"] { height: 100%; }
div[class*="st-key-card_"] { height: 100%; }
div[class*="st-key-card_"] > div:first-child, div[class*="st-key-card_"] > div:first-child div:has(.card-top) { flex: 1 1 auto; display: flex; flex-direction: column; }
.card-top { flex: 1 1 auto; display: flex; flex-direction: column; }
.card-top .name { flex: 1 1 auto; }

/* tres columnas también en el celular */
div[data-testid="stHorizontalBlock"] { flex-wrap: nowrap !important; gap: .6rem !important; }
div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"], div[data-testid="stHorizontalBlock"] > div[data-testid="column"] { min-width: 0 !important; flex: 1 1 0 !important; width: auto !important; }
@media (max-width: 640px) {
  .block-container { padding-left: .8rem; padding-right: .8rem; }
  .card-top .emoji { font-size: 2.2rem; }
  .card-top .name { font-size: .88rem; }
  .card-top .status, .card-top .own { font-size: .72rem; }
  .stButton > button { min-height: 38px; font-size: .78rem; padding: 0 .2rem; }
  div[data-testid="stVerticalBlockBorderWrapper"] > div { padding: .5rem !important; }
}

.confetti span { position: fixed; top: -50px; z-index: 9999; pointer-events: none; animation: fall var(--d) linear var(--dl) forwards; }
@keyframes fall { to { transform: translateY(115vh) rotate(360deg); opacity: 0; } }
@media (prefers-reduced-motion: reduce) { .confetti { display: none; } }
.admin-badge { display: inline-block; background: var(--ink); color: var(--bg); font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; padding: 3px 9px; border-radius: 6px; }
</style>
"""

GUESS = [
    ("bebid|gaseosa|jugo|agua", "🥤"), ("hielo", "🧊"), ("tort|pastel", "🎂"), ("pizza", "🍕"),
    ("cerve|chela", "🍺"), ("vino|pisco|ron", "🍷"), ("papas|snack", "🍿"), ("ensalada", "🥗"),
]


# ---------------------------------------------------------------- datos
@st.cache_resource
def get_client():
    if os.environ.get("CUMPLE_DEMO"):
        from demo_db import DemoClient
        return DemoClient()
    from supabase import create_client
    return create_client(st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_SERVICE_KEY"])


@st.cache_data(ttl=5, show_spinner=False)
def load_data():
    sb = get_client()
    items = sb.table("items").select("*").order("sort").order("id").execute().data
    contribs = sb.table("contributions").select("*").execute().data
    rows = sb.table("settings").select("*").execute().data
    for it in items:
        it["needed"] = float(it["needed"])
    for c in contribs:
        c["qty"] = float(c["qty"])
    return items, contribs, {r["key"]: r["value"] for r in rows}


def refresh():
    load_data.clear()


def gkey(name: str) -> str:
    return " ".join(name.lower().split())


def clean(name: str) -> str:
    return " ".join(name.split())


def fmt(n: float) -> str:
    return f"{n:,.2f}".rstrip("0").rstrip(".").replace(",", "·").replace(".", ",").replace("·", ".")


def esc(s) -> str:
    return html.escape(str(s))


def guarded(fn):
    """Ejecuta una escritura y deja un mensaje si falla, sin tumbar la app."""
    def run(*a, **k):
        try:
            fn(*a, **k)
        except Exception as e:  # noqa: BLE001
            st.session_state["error"] = "No se pudo guardar. Intenta de nuevo en un momento."
            print("DB error:", repr(e))
    return run


# ---------------------------------------------------------------- acciones (callbacks)
def on_name_change():
    """Al cambiar el nombre, las cantidades vuelven a lo que esa persona ya había anotado."""
    items, contribs, _ = load_data()
    key = gkey(st.session_state.get("guest", ""))
    mine = {c["item_id"]: c["qty"] for c in contribs if c["guest_key"] == key}
    for it in items:
        st.session_state[f"qty_{it['id']}"] = float(mine.get(it["id"], 0.0))
    st.session_state["name_error"] = False


@guarded
def bump(qk, delta):
    st.session_state[qk] = max(0.0, float(st.session_state.get(qk) or 0) + delta)


def save_contribution(it):
    name = clean(st.session_state.get("guest", ""))
    if not name:
        st.session_state["name_error"] = True
        return
    qty = float(st.session_state.get(f"qty_{it['id']}", 0) or 0)
    if qty <= 0:
        return
    get_client().table("contributions").upsert(
        {"item_id": it["id"], "guest_name": name, "guest_key": gkey(name), "qty": qty,
         "updated_at": datetime.now(timezone.utc).isoformat()},
        on_conflict="item_id,guest_key",
    ).execute()
    refresh()
    st.session_state["name_error"] = False
    st.session_state["celebrate"] = True
    st.session_state["flash"] = f"¡Anotado, {name.split()[0]}! Llevas {fmt(qty)} {it['unit']} de {it['name']}."


@guarded
def remove_mine(it):
    key = gkey(st.session_state.get("guest", ""))
    get_client().table("contributions").delete().eq("item_id", it["id"]).eq("guest_key", key).execute()
    st.session_state[f"qty_{it['id']}"] = 0.0
    refresh()


@guarded
def admin_delete_contribution(cid):
    get_client().table("contributions").delete().eq("id", cid).execute()
    refresh()


# ---------------------------------------------------------------- piezas visuales
def emoji_of(it):
    import re
    if it.get("emoji"):
        return it["emoji"]
    for pat, e in GUESS:
        if re.search(pat, it["name"], re.I):
            return e
    return "🎁"


def confetti():
    pieces = []
    for i in range(40):
        e = ["🎉", "🎈", "🎂", "✨", "🥳", "🎁", "🍰"][i % 7]
        pieces.append(
            f'<span style="left:{random.uniform(0, 100):.0f}%;font-size:{random.randint(20, 40)}px;'
            f'--d:{random.uniform(2.5, 4.5):.1f}s;--dl:{random.uniform(0, 1.2):.1f}s">{e}</span>'
        )
    st.markdown(f'<div class="confetti">{"".join(pieces)}</div>', unsafe_allow_html=True)


def bar_html(pct, full):
    return f'<div class="bar{" full" if full else ""}"><i style="width:{pct}%"></i></div>'


def hero(settings):
    st.markdown(
        f'<div class="hero"><div class="big">{esc(settings.get("emoji") or "🎉")}</div>'
        f'<h1>{esc(settings.get("title") or "Mi cumpleaños")}</h1>'
        f'<p>{esc(settings.get("details") or "Anota qué vas a llevar y mira qué falta.")}</p></div><hr>',
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------- vista de invitados
def guest_view():
    items, contribs, settings = load_data()
    hero(settings)

    if st.session_state.pop("celebrate", False):
        confetti()
    if msg := st.session_state.pop("flash", None):
        st.toast(msg, icon="🎉")
    if err := st.session_state.pop("error", None):
        st.markdown(f'<div class="alert">{esc(err)}</div>', unsafe_allow_html=True)

    with st.container(border=True):
        st.text_input("Tu nombre", key="guest", placeholder="Nombre y apellido", max_chars=40, on_change=on_name_change)
        if st.session_state.get("name_error"):
            st.markdown('<div class="alert">Escribe tu nombre para poder anotarte.</div>', unsafe_allow_html=True)
        else:
            st.caption("Así te van a identificar al anotarte. Si vuelves, escribe el mismo nombre para cambiar tu aporte.")

    if not items:
        st.info("Todavía no hay nada en la lista. Vuelve en un rato.")
        return

    key = gkey(st.session_state.get("guest", ""))
    totals, mine = {}, {}
    for c in contribs:
        totals[c["item_id"]] = totals.get(c["item_id"], 0.0) + c["qty"]
        if key and c["guest_key"] == key:
            mine[c["item_id"]] = c["qty"]

    chosen = [it for it in items if mine.get(it["id"], 0) > 0]
    if chosen:
        first = esc(clean(st.session_state.get("guest", "")).split()[0])
        tags = "".join(f'<span class="tag">{esc(emoji_of(it))} {esc(it["name"])} · {fmt(mine[it["id"]])} {esc(it["unit"])}</span>' for it in chosen)
        st.markdown(f'<div class="mine"><b>Tu aporte, {first}</b><br>{tags}</div>', unsafe_allow_html=True)

    for start in range(0, len(items), 3):
        cols = st.columns(3)
        for col, it in zip(cols, items[start:start + 3]):
            with col, st.container(border=True, key=f"card_{it['id']}"):
                total = totals.get(it["id"], 0.0)
                m = mine.get(it["id"], 0.0)
                covered = total >= it["needed"]
                pct = min(100, round(total / it["needed"] * 100))
                if covered:
                    extra = f" · sobran {fmt(total - it['needed'])}" if total > it["needed"] else ""
                    status = f'<div class="status ok">✓ Completado{extra}</div>'
                else:
                    word = (it["unit"].split() or [""])[0].lower()
                    cuantos = "cuántas" if word.endswith("as") or word == "unidades" else "cuántos"
                    status = f'<div class="status">Anota {cuantos} <b>{esc(it["unit"])}</b> vas a llevar</div>'
                own = f'<div class="own">Llevas {fmt(m)} {esc(it["unit"])}</div>' if m > 0 else ""
                st.markdown(
                    f'<div class="card-top"><div class="emoji">{esc(emoji_of(it))}</div>'
                    f'<div class="name">{esc(it["name"])}</div>{status}{bar_html(pct, covered)}{own}</div>',
                    unsafe_allow_html=True,
                )
                qk = f"qty_{it['id']}"
                if qk not in st.session_state:
                    st.session_state[qk] = float(m)
                step = 1.0 if it["needed"] >= 5 else 0.5
                st.number_input(
                    f"Cantidad de {it['name']} ({it['unit']})", min_value=0.0, step=step,
                    format="%g", key=qk, label_visibility="collapsed",
                )
                minus, plus = st.columns(2)
                minus.button("−", key=f"dn_{it['id']}", on_click=bump, args=(qk, -step))
                plus.button("+", key=f"up_{it['id']}", on_click=bump, args=(qk, step))
                st.button("Actualizar" if m > 0 else "Me anoto", key=f"go_{it['id']}", type="primary",
                          on_click=save_contribution, args=(it,))
                if m > 0:
                    st.button("Quitar mi aporte", key=f"rm_{it['id']}", on_click=remove_mine, args=(it,))


# ---------------------------------------------------------------- panel de organización (?admin=1)
def admin_gate() -> bool:
    if st.session_state.get("is_admin"):
        return True
    try:
        secret = st.secrets["ADMIN_PASSWORD"]
    except Exception:  # noqa: BLE001
        st.error("Falta ADMIN_PASSWORD en los secretos de la app.")
        return False
    st.markdown('<span class="admin-badge">Organización</span>', unsafe_allow_html=True)
    with st.form("login"):
        pw = st.text_input("Contraseña", type="password")
        if st.form_submit_button("Entrar"):
            if hmac.compare_digest(pw.encode(), str(secret).encode()):
                st.session_state["is_admin"] = True
                st.rerun()
            time.sleep(1)
            st.error("Contraseña incorrecta.")
    return False


def admin_view():
    if not admin_gate():
        return
    items, contribs, settings = load_data()
    st.markdown('<span class="admin-badge">Organización</span>', unsafe_allow_html=True)
    st.title("Panel del cumple")
    if err := st.session_state.pop("error", None):
        st.error(err)

    totals = {}
    for c in contribs:
        totals[c["item_id"]] = totals.get(c["item_id"], 0.0) + c["qty"]
    covered = sum(1 for it in items if totals.get(it["id"], 0) >= it["needed"])
    people = len({c["guest_key"] for c in contribs})

    t_res, t_aportes, t_items, t_event = st.tabs(["Resumen", "Aportes", "Ítems", "Evento"])

    with t_res:
        a, b, c = st.columns(3)
        a.metric("Cosas cubiertas", f"{covered}/{len(items)}")
        b.metric("Pendientes", len(items) - covered)
        c.metric("Personas", people)
        for it in items:
            total = totals.get(it["id"], 0.0)
            full = total >= it["needed"]
            falta = "Cubierto" if full else f"Faltan {fmt(it['needed'] - total)} {esc(it['unit'])}"
            st.markdown(
                f'**{esc(emoji_of(it))} {esc(it["name"])}** · {fmt(total)} de {fmt(it["needed"])} {esc(it["unit"])} · {falta}'
                + bar_html(min(100, round(total / it["needed"] * 100)), full), unsafe_allow_html=True)

    with t_aportes:
        if not contribs:
            st.write("Todavía nadie se anotó.")
        for it in items:
            rows = sorted([c for c in contribs if c["item_id"] == it["id"]], key=lambda c: c["guest_name"].lower())
            if not rows:
                continue
            with st.expander(f"{emoji_of(it)} {it['name']} · {len(rows)} aportes"):
                for c in rows:
                    l, r = st.columns([4, 1])
                    l.write(f"**{c['guest_name']}** · {fmt(c['qty'])} {it['unit']}")
                    r.button("Quitar", key=f"adel_{c['id']}", on_click=admin_delete_contribution, args=(c["id"],))

    with t_items:
        st.subheader("Agregar a la lista")
        with st.form("add_item", clear_on_submit=True):
            n = st.text_input("Qué hace falta")
            c1, c2, c3 = st.columns(3)
            needed = c1.number_input("Cantidad", min_value=0.0, step=1.0, format="%g")
            unit = c2.text_input("Unidad", value="unidades")
            emoji = c3.text_input("Emoji", placeholder="auto")
            if st.form_submit_button("Agregar", type="primary"):
                if n.strip() and needed > 0:
                    nxt = max([it["sort"] for it in items], default=0) + 10
                    get_client().table("items").insert(
                        {"name": n.strip(), "emoji": emoji.strip() or "🎁", "unit": unit.strip() or "unidades",
                         "needed": needed, "sort": nxt}).execute()
                    refresh()
                    st.rerun()
        st.subheader("Editar o borrar")
        for it in items:
            with st.expander(f"{emoji_of(it)} {it['name']} · {fmt(it['needed'])} {it['unit']}"):
                with st.form(f"edit_{it['id']}"):
                    n = st.text_input("Nombre", value=it["name"])
                    c1, c2, c3 = st.columns(3)
                    needed = c1.number_input("Cantidad", min_value=0.0, step=1.0, format="%g", value=float(it["needed"]))
                    unit = c2.text_input("Unidad", value=it["unit"])
                    emoji = c3.text_input("Emoji", value=it.get("emoji") or "")
                    sure = st.checkbox("Confirmo que quiero borrarlo (se pierden sus aportes)")
                    save, delete = st.columns(2)
                    if save.form_submit_button("Guardar", type="primary") and n.strip() and needed > 0:
                        get_client().table("items").update(
                            {"name": n.strip(), "unit": unit.strip() or "unidades", "emoji": emoji.strip() or "🎁",
                             "needed": needed}).eq("id", it["id"]).execute()
                        refresh()
                        st.rerun()
                    if delete.form_submit_button("Borrar") and sure:
                        get_client().table("items").delete().eq("id", it["id"]).execute()
                        refresh()
                        st.rerun()

    with t_event:
        with st.form("event"):
            e = st.text_input("Emoji", value=settings.get("emoji", "🎉"))
            t = st.text_input("Título", value=settings.get("title", ""))
            d = st.text_input("Fecha, hora y lugar", value=settings.get("details", ""),
                              placeholder="Sábado 5 de diciembre · 20:00 · Mi casa")
            if st.form_submit_button("Guardar", type="primary"):
                get_client().table("settings").upsert(
                    [{"key": "emoji", "value": e.strip() or "🎉"}, {"key": "title", "value": t.strip() or "Mi cumpleaños"},
                     {"key": "details", "value": d.strip() or "Anota qué vas a llevar y mira qué falta."}],
                    on_conflict="key").execute()
                refresh()
                st.success("Guardado.")

    if st.button("Salir del panel"):
        st.session_state["is_admin"] = False
        st.rerun()


# ---------------------------------------------------------------- arranque
st.markdown(CSS, unsafe_allow_html=True)
try:
    get_client()
except Exception:  # noqa: BLE001
    st.error("Falta conectar la base de datos.")
    st.markdown(
        "Crea `.streamlit/secrets.toml` con `SUPABASE_URL`, `SUPABASE_SERVICE_KEY` y `ADMIN_PASSWORD` "
        "(mira `.streamlit/secrets.toml.example` y el README). Para probar sin Supabase, arranca con `CUMPLE_DEMO=1`."
    )
    st.stop()

try:
    if "admin" in st.query_params:
        admin_view()
    else:
        guest_view()
except Exception as exc:  # noqa: BLE001
    print("App error:", repr(exc))
    st.error("No se pudo cargar la lista. Recarga la página en un momento.")
