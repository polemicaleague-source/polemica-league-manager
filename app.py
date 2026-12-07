import importlib
import streamlit as st
import dati_regole
from disponibilita_pre_partita import render_disponibilita_pre_partita
from motore_partita import render_partita_a_blocchi
from torneo_live import render_pre_partita_torneo


st.set_page_config(
    page_title="Polemica League Manager",
    page_icon="⚽",
    layout="wide",
)


def _carica_modulo(nome_modulo: str):
    try:
        return importlib.import_module(nome_modulo)
    except Exception:
        return None


def _trova_render_in_modulo(mod, prefissi: list[str], indice_fallback: int = 0):
    if mod is None:
        return None
    for pref in prefissi:
        fn = getattr(mod, pref, None)
        if callable(fn):
            return fn
    candidati = [
        getattr(mod, nome)
        for nome in dir(mod)
        if nome.startswith("render_") and callable(getattr(mod, nome))
    ]
    if candidati:
        return candidati[min(indice_fallback, len(candidati) - 1)]
    return None


mod_stile = _carica_modulo("stile")
mod_squadra = _carica_modulo("step_squadra")
mod_torneo = _carica_modulo("step_torneo")
mod_riepilogo = _carica_modulo("riepilogo")

fn_step_1 = _trova_render_in_modulo(mod_stile, ["render_step_1_identita", "render_step_1"], 0)
fn_step_2 = _trova_render_in_modulo(mod_stile, ["render_step_2_stile", "render_step_2"], 1)
fn_step_3 = _trova_render_in_modulo(mod_stile, ["render_step_3_tattica_ruolo", "render_step_3"], 2)
fn_step_4 = _trova_render_in_modulo(mod_squadra, ["render_step_4_squadra_rosa", "render_step_4"], 0)
fn_step_5 = _trova_render_in_modulo(mod_torneo, ["render_step_5_torneo", "render_step_5"], 0)
fn_step_6 = _trova_render_in_modulo(mod_riepilogo, ["render_step_6_riepilogo", "render_riepilogo", "render_step_6"], 0)


_FALLBACK_IDENTITA_STILE = {
    "nome": "Mister",
    "cognome": "Polemica",
    "stile": "Equilibrata",
}
_FALLBACK_TATTICA_RUOLO = {
    "modulo": "3-2-1",
    "stile_gioco": "Equilibrata",
    "ruolo_allenatore": "Mister",
}
_FALLBACK_SQUADRA_ROSA = {
    "nome_squadra": "Polemica Team",
    "seed_pool": 2026,
    "scelti_ids": [],
    "vice_id": None,
    "pres_id": None,
    "resp_id": None,
}
_FALLBACK_TORNEO = {
    "nome_torneo": "Polemica League",
    "formula": "Campionato",
    "n_squadre": 8,
    "seed_rivali": 2026,
}


def _inizializza_sessione():
    fn_esistente = getattr(dati_regole, "inizializza_sessione", None)
    if callable(fn_esistente):
        fn_esistente()

    d_is = getattr(dati_regole, "DEFAULT_IDENTITA_STILE", _FALLBACK_IDENTITA_STILE)
    d_tr = getattr(dati_regole, "DEFAULT_TATTICA_RUOLO", _FALLBACK_TATTICA_RUOLO)
    d_sr = getattr(dati_regole, "DEFAULT_SQUADRA_ROSA", _FALLBACK_SQUADRA_ROSA)
    d_tor = getattr(dati_regole, "DEFAULT_TORNEO", _FALLBACK_TORNEO)

    if "step" not in st.session_state:
        st.session_state.step = 1
    if "data_identita_stile" not in st.session_state:
        st.session_state.data_identita_stile = dict(d_is) if isinstance(d_is, dict) else dict(_FALLBACK_IDENTITA_STILE)
    if "data_tattica_ruolo" not in st.session_state:
        st.session_state.data_tattica_ruolo = dict(d_tr) if isinstance(d_tr, dict) else dict(_FALLBACK_TATTICA_RUOLO)
    if "data_squadra_rosa" not in st.session_state:
        st.session_state.data_squadra_rosa = dict(d_sr) if isinstance(d_sr, dict) else dict(_FALLBACK_SQUADRA_ROSA)
    if "data_torneo" not in st.session_state:
        st.session_state.data_torneo = dict(d_tor) if isinstance(d_tor, dict) else dict(_FALLBACK_TORNEO)


_inizializza_sessione()


def vai_a_step(nuovo_step: int):
    st.session_state.step = int(nuovo_step)
    st.rerun()


st.markdown(
    """
    <style>
        .hero-banner {
            background: linear-gradient(90deg, #103b1e 0%, #1d5e32 55%, #123f21 100%);
            color: #ffffff;
            padding: 18px 24px;
            border-radius: 14px;
            margin-bottom: 14px;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.14);
        }
        .hero-kicker {
            font-size: 0.75rem;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #b7f0c8;
            font-weight: 700;
            margin-bottom: 4px;
        }
        .hero-title {
            font-size: 1.7rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.2;
        }
        .hero-sub {
            margin: 6px 0 0 0;
            font-size: 0.92rem;
            color: #e6f7ec;
        }
        .step-badge {
            display: inline-block;
            background-color: #e8f5ec;
            color: #144d27;
            border: 1px solid #b5dfc2;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 700;
            margin-bottom: 8px;
        }
        .club-card {
            background-color: #f8faf9;
            border: 1px solid #dce5df;
            border-radius: 12px;
            padding: 14px 16px;
            margin-bottom: 10px;
        }
        .club-role-label {
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #4b6353;
            font-weight: 700;
            margin-bottom: 4px;
        }
    </style>
    <div class="hero-banner">
        <div class="hero-kicker">Polemica League · Matchday &amp; Run Setup</div>
        <h1 class="hero-title">⚽ POLEMICA LEAGUE MANAGER</h1>
        <p class="hero-sub">Questionario di inizio RUN: imposta identità, modulo, mazzo tattico, rosa e dirigenza della tua squadra.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

step_labels = {
    1: "Step 1/6 · Identità & Allenatore",
    2: "Step 2/6 · Stile & Filosofia",
    3: "Step 3/6 · Tattica & Ruolo",
    4: "Step 4/6 · Squadra, Rosa & Staff",
    5: "Step 5/6 · Configurazione Torneo",
    6: "Step 6/6 · Riepilogo & Avvio RUN",
    7: "Matchday · Torneo Live",
    8: "Pre-Partita · Recap, Disponibilità & Lista 14",
    9: "Matchday · Partita a Blocchi",
}

step_corrente = int(st.session_state.step)
st.progress(
    min(step_corrente, 8) / 8,
    text=step_labels.get(step_corrente, "Matchday · Partita a Blocchi"),
)

_STEP_HANDLERS = {
    1: fn_step_1,
    2: fn_step_2,
    3: fn_step_3,
    4: fn_step_4,
    5: fn_step_5,
    6: fn_step_6,
    7: render_pre_partita_torneo,
    8: render_disponibilita_pre_partita,
}

if step_corrente >= 9:
    render_partita_a_blocchi(vai_a_step)
else:
    handler = _STEP_HANDLERS.get(step_corrente)
    if callable(handler):
        handler(vai_a_step)
    else:
        st.info(f"Step {step_corrente} non disponibile nel modulo corrente.")
        c1, c2 = st.columns(2)
        with c1:
            if st.button("← Indietro"):
                vai_a_step(max(1, step_corrente - 1))
        with c2:
            if st.button("Vai al Torneo →", type="primary"):
                vai_a_step(7)
