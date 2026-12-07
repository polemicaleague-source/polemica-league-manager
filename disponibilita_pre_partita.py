import pandas as pd
import streamlit as st
from dati_regole import ORDINE_RUOLI, calcola_stato_completo, genera_pool_40


def _ottieni_rosa_completa_utente():
    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo
    d_sr = st.session_state.data_squadra_rosa

    _, is_gioc_all, _, _, scheda_ag = calcola_stato_completo(d_is, d_tr)
    nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
    pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(d_sr["seed_pool"]))
    by_id = {g["ID"]: g for g in pool_40}

    rosa = []
    if scheda_ag:
        rosa.append(dict(scheda_ag))
    for gid in d_sr["scelti_ids"]:
        if gid in by_id:
            rosa.append(dict(by_id[gid]))

    rosa.sort(key=lambda g: (0 if g["ID"] == 0 else 1, ORDINE_RUOLI.get(g["Ruolo"], 9), -g["OVR"]))
    return rosa


def _trova_prossima_partita_utente(stato):
    sq_utente = stato["sq_utente"]
    struttura = stato["struttura"]

    if struttura["tipo"] == "coppa":
        for t in struttura["turni"]:
            for m in t["partite"]:
                if not m["giocata"] and sq_utente in (m["casa"], m["trasferta"]):
                    return t["nome_turno"], m
        return None, None

    g_idx = stato["giornata_corrente"] - 1
    giornate = struttura["giornate"]
    if g_idx < len(giornate):
        for m in giornate[g_idx]:
            if not m["giocata"] and sq_utente in (m["casa"], m["trasferta"]):
                return f"Giornata {stato['giornata_corrente']} (Girone)", m
        return None, None

    for t in struttura.get("playoff_turni", []):
        for m in t["partite"]:
            if not m["giocata"] and sq_utente in (m["casa"], m["trasferta"]):
                return t["nome_turno"], m

    return None, None


def render_disponibilita_pre_partita(vai_a_step):
    stato = st.session_state.get("torneo_live")
    if not stato:
        vai_a_step(7)
        return

    st.markdown('<span class="step-badge">Disponibilità Pre-Partita</span>', unsafe_allow_html=True)
    titolo_turno, match_utente = _trova_prossima_partita_utente(stato)
    rosa = _ottieni_rosa_completa_utente()

    if not match_utente:
        st.info("La tua squadra non ha una partita in programma in questo momento. Torna alla schermata del torneo.")
        if st.button("← Torna al Torneo"):
            vai_a_step(7)
        return

    avversaria = match_utente["trasferta"] if match_utente["casa"] == stato["sq_utente"] else match_utente["casa"]
    st.header(f"📋 Disponibilità Pre-Partita — {stato['sq_utente']} vs {avversaria}")
    st.caption(f"{stato['nome_torneo']} · {titolo_turno} · Scegli quali giocatori portare per questa partita.")

    if not rosa:
        st.warning("Non ci sono giocatori nella rosa configurata. Torna alla Tappa 3 per completare la rosa.")
        col_a, col_b = st.columns(2)
        with col_a:
            if st.button("← Vai alla Rosa (Tappa 3)"):
                vai_a_step(3)
        with col_b:
            if st.button("Torna al Torneo"):
                vai_a_step(7)
        return

    max_convocabili = min(14, len(rosa))
    default_ids = st.session_state.get("convocati_ids", [])
    valid_defaults = [g["ID"] for g in rosa if g["ID"] in default_ids][:max_convocabili]
    if not valid_defaults:
        valid_defaults = [g["ID"] for g in rosa[:max_convocabili]]

    opzioni_gioc = {
        f"#{g['ID']:02d} [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} · Stam {g['Stamina']} · Tratto: {g['Tratto']}": g["ID"]
        for g in rosa
    }
    label_by_id = {v: k for k, v in opzioni_gioc.items()}

    df_rosa = pd.DataFrame(rosa)[["ID", "Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto"]]
    st.dataframe(df_rosa, use_container_width=True, hide_index=True)

    c_auto, c_clear = st.columns([1, 1])
    with c_auto:
        if st.button("⚡ Seleziona migliori per Stamina & OVR"):
            migliori = sorted(rosa, key=lambda x: (x["Stamina"], x["OVR"]), reverse=True)[:max_convocabili]
            st.session_state.convocati_ids = [g["ID"] for g in migliori]
            st.rerun()
    with c_clear:
        if st.button("🧹 Svuota selezione"):
            st.session_state.convocati_ids = []
            st.rerun()

    scelte_lbl = st.multiselect(
        f"Giocatori da portare per la prossima partita (massimo {max_convocabili})",
        options=list(opzioni_gioc.keys()),
        default=[label_by_id[i] for i in valid_defaults if i in label_by_id],
        max_selections=max_convocabili,
    )
    scelti_ids = [opzioni_gioc[lbl] for lbl in scelte_lbl]

    convocati = [g for g in rosa if g["ID"] in scelti_ids]
    st.markdown(f"#### Convocati selezionati ({len(convocati)} / {max_convocabili})")
    if convocati:
        df_conv = pd.DataFrame(convocati)[["Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto"]]
        st.dataframe(df_conv, use_container_width=True, hide_index=True)
    else:
        st.warning("Seleziona almeno un giocatore da portare per la partita.")

    st.markdown("")
    col_back, col_save = st.columns([1, 3])
    with col_back:
        if st.button("← Torna al Torneo"):
            vai_a_step(7)
    with col_save:
        if st.button("Conferma Convocati per la Partita →", type="primary", disabled=len(convocati) == 0):
            st.session_state.convocati_ids = scelti_ids
            st.session_state.disponibilita_confermata_turno = (stato["giornata_corrente"], titolo_turno)
            vai_a_step(7)
