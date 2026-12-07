import importlib
import inspect
import streamlit as st
import dati_regole
from disponibilita_pre_partita import render_disponibilita_pre_partita
from motore_partita import render_partita_a_blocchi
from stile import applica_stile_calcistico, mostra_banner_stadio, mostra_lavagna_modulo
from torneo_live import render_pre_partita_torneo


st.set_page_config(
    page_title="Polemica League Manager",
    page_icon="⚽",
    layout="wide",
)

applica_stile_calcistico()


def _carica_modulo(nome_modulo: str):
    try:
        return importlib.import_module(nome_modulo)
    except Exception:
        return None


def _trova_funzione(mod, nomi_preferiti: list[str]):
    if mod is None:
        return None
    for nome in nomi_preferiti:
        fn = getattr(mod, nome, None)
        if callable(fn):
            return fn
    for attr in dir(mod):
        if attr.startswith("_"):
            continue
        val = getattr(mod, attr)
        if callable(val) and (
            attr.startswith("render")
            or attr.startswith("step_")
            or attr.startswith("mostra_")
        ):
            return val
    return None


def _invoca_handler(fn, vai_a_step):
    try:
        sig = inspect.signature(fn)
        params = [
            p
            for p in sig.parameters.values()
            if p.kind
            in (
                inspect.Parameter.POSITIONAL_ONLY,
                inspect.Parameter.POSITIONAL_OR_KEYWORD,
            )
        ]
        if len(params) == 0:
            fn()
        else:
            fn(vai_a_step)
    except TypeError:
        fn()


def _modulo_default_valido():
    moduli_dict = getattr(dati_regole, "MODULI", None)
    if isinstance(moduli_dict, dict) and moduli_dict:
        for chiave_comune in ("3-2-1", "3-1-2", "2-3-1", "2-2-2"):
            if chiave_comune in moduli_dict:
                return chiave_comune
        return next(iter(moduli_dict.keys()))
    return "3-2-1"


_mod_def = _modulo_default_valido()

_FALLBACK_IDENTITA_STILE = {
    "nome": "Mister",
    "cognome": "Polemica",
    "stile": "Equilibrata",
    "mod_label": _mod_def,
}
_FALLBACK_TATTICA_RUOLO = {
    "modulo": _mod_def,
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


def _garantisci_mod_label_valido(d_is: dict):
    moduli_dict = getattr(dati_regole, "MODULI", None)
    curr = d_is.get("mod_label")
    if isinstance(moduli_dict, dict) and moduli_dict:
        if curr not in moduli_dict:
            d_is["mod_label"] = _mod_def
    elif not curr:
        d_is["mod_label"] = _mod_def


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
        st.session_state.data_identita_stile = (
            dict(d_is) if isinstance(d_is, dict) else dict(_FALLBACK_IDENTITA_STILE)
        )
    if "data_tattica_ruolo" not in st.session_state:
        st.session_state.data_tattica_ruolo = (
            dict(d_tr) if isinstance(d_tr, dict) else dict(_FALLBACK_TATTICA_RUOLO)
        )
    if "data_squadra_rosa" not in st.session_state:
        st.session_state.data_squadra_rosa = (
            dict(d_sr) if isinstance(d_sr, dict) else dict(_FALLBACK_SQUADRA_ROSA)
        )
    if "data_torneo" not in st.session_state:
        st.session_state.data_torneo = (
            dict(d_tor) if isinstance(d_tor, dict) else dict(_FALLBACK_TORNEO)
        )

    if isinstance(st.session_state.data_identita_stile, dict):
        _garantisci_mod_label_valido(st.session_state.data_identita_stile)


_inizializza_sessione()


def vai_a_step(nuovo_step: int):
    st.session_state.step = int(nuovo_step)
    st.rerun()


def _render_step_1_2_3(step_num: int, vai_a_step):
    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo

    if step_num == 1:
        st.markdown('<span class="step-badge">Step 1 · Identità Allenatore</span>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            d_is["nome"] = st.text_input("Nome", value=d_is.get("nome", "Mister"))
        with c2:
            d_is["cognome"] = st.text_input("Cognome", value=d_is.get("cognome", "Polemica"))
        if st.button("Avanti → Stile & Modulo", type="primary"):
            vai_a_step(2)

    elif step_num == 2:
        st.markdown('<span class="step-badge">Step 2 · Stile & Filosofia</span>', unsafe_allow_html=True)
        stili = ["Equilibrata", "Offensiva", "Contropiede", "Pressing Alto", "Difensiva"]
        stile_att = d_is.get("stile", "Equilibrata")
        idx_s = stili.index(stile_att) if stile_att in stili else 0
        scelta_stile = st.selectbox("Stile di gioco", stili, index=idx_s)
        d_is["stile"] = scelta_stile
        d_tr["stile_gioco"] = scelta_stile

        c1, c2 = st.columns(2)
        with c1:
            if st.button("← Indietro"):
                vai_a_step(1)
        with c2:
            if st.button("Avanti → Tattica & Ruolo", type="primary"):
                vai_a_step(3)

    else:
        st.markdown('<span class="step-badge">Step 3 · Tattica & Ruolo</span>', unsafe_allow_html=True)
        moduli_dict = getattr(dati_regole, "MODULI", None)
        opzioni_mod = list(moduli_dict.keys()) if isinstance(moduli_dict, dict) and moduli_dict else ["3-2-1", "2-3-1", "3-1-2", "2-2-2", "1-2-3", "4-1-1"]
        mod_att = d_is.get("mod_label") or d_tr.get("modulo") or opzioni_mod[0]
        idx_m = opzioni_mod.index(mod_att) if mod_att in opzioni_mod else 0
        scelta_mod = st.selectbox("Modulo (Calcio a 7)", opzioni_mod, index=idx_m)
        d_is["mod_label"] = scelta_mod
        d_tr["modulo"] = scelta_mod

        ruoli = ["Mister", "Giocatore-Allenatore"]
        ruolo_att = d_tr.get("ruolo_allenatore", "Mister")
        idx_r = ruoli.index(ruolo_att) if ruolo_att in ruoli else 0
        d_tr["ruolo_allenatore"] = st.radio("Ruolo in panchina/campo", ruoli, index=idx_r, horizontal=True)

        mostra_lavagna_modulo(scelta_mod)

        c1, c2 = st.columns(2)
        with c1:
            if st.button("← Indietro"):
                vai_a_step(2)
        with c2:
            if st.button("Avanti → Squadra, Rosa & Staff", type="primary"):
                vai_a_step(4)


mostra_banner_stadio()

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

mod_squadra = _carica_modulo("step_squadra")
mod_torneo = _carica_modulo("step_torneo")
mod_riepilogo = _carica_modulo("riepilogo")

fn_step_4 = _trova_funzione(mod_squadra, ["render_step_4_squadra_rosa", "render_step_4"])
fn_step_5 = _trova_funzione(mod_torneo, ["render_step_5_torneo", "render_step_5"])
fn_step_6 = _trova_funzione(mod_riepilogo, ["render_step_6_riepilogo", "render_riepilogo", "render_step_6"]) or _trova_funzione(
    mod_torneo, ["render_step_6_riepilogo", "render_riepilogo", "render_step_6"]
)

if step_corrente in (1, 2, 3):
    _render_step_1_2_3(step_corrente, vai_a_step)
elif step_corrente == 4 and callable(fn_step_4):
    _invoca_handler(fn_step_4, vai_a_step)
elif step_corrente == 5 and callable(fn_step_5):
    _invoca_handler(fn_step_5, vai_a_step)
elif step_corrente == 6 and callable(fn_step_6):
    _invoca_handler(fn_step_6, vai_a_step)
elif step_corrente == 7:
    _invoca_handler(render_pre_partita_torneo, vai_a_step)
elif step_corrente == 8:
    _invoca_handler(render_disponibilita_pre_partita, vai_a_step)
elif step_corrente >= 9:
    _invoca_handler(render_partita_a_blocchi, vai_a_step)
else:
    st.info(f"Step {step_corrente} non disponibile.")
    if st.button("Vai al Torneo (Step 7) →", type="primary"):
        vai_a_step(7)
