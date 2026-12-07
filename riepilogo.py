import pandas as pd
import streamlit as st
from dati_regole import calcola_stato_completo, genera_pool_40
from step_torneo import descrivi_struttura_torneo, ottieni_rivali_configurati
from stile import mostra_lavagna_modulo, mostra_stato_in_fondo


def _formatta_membro_staff(membro):
    if not membro:
        return "—"
    return f"{membro['Nome']} (Skill {membro['Skill Staff']})"


def render_riepilogo(vai_a_step, solo_squadra=False):
    badge_txt = "Riepilogo della Squadra" if solo_squadra else "Riepilogo Completo · Squadra & Torneo"
    st.markdown(f'<span class="step-badge">{badge_txt}</span>', unsafe_allow_html=True)

    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo
    d_sr = st.session_state.data_squadra_rosa
    d_tor = st.session_state.data_torneo

    schieramento, is_gioc_all, stats, carte, scheda_ag = calcola_stato_completo(d_is, d_tr)

    nome_completo = f"{d_is['nome']} {d_is['cognome']}".strip()
    if d_is["soprannome"]:
        nome_completo += f" ('{d_is['soprannome']}')"

    nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
    pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(d_sr["seed_pool"]))
    by_id = {g["ID"]: g for g in pool_40}

    vice_txt = _formatta_membro_staff(by_id.get(d_sr["vice_id"]))
    pres_txt = _formatta_membro_staff(by_id.get(d_sr["pres_id"]))
    resp_txt = _formatta_membro_staff(by_id.get(d_sr["resp_id"]))

    idea_nome = d_is["idea_label"].split(" (")[0]
    tatt_nome = d_tr["tatt_label"].split(" (")[0]
    spec_nome = d_tr["spec_label"].split(" (")[0]
    modalita_nome = "Giocatore-allenatore" if is_gioc_all else "Solo allenatore"

    st.header(f"🛡️ {d_sr['nome_squadra']}")
    st.markdown(
        f'<div class="club-card">'
        f'<div class="club-role-label">Identità & Impostazione Tattica</div>'
        f'<strong>Allenatore:</strong> {nome_completo} &nbsp;·&nbsp; '
        f'<strong>Modalità:</strong> {modalita_nome} &nbsp;·&nbsp; '
        f'<strong>Modulo:</strong> {schieramento}<br>'
        f'<strong>Idea di gioco:</strong> {idea_nome} &nbsp;·&nbsp; '
        f'<strong>Tattica:</strong> {tatt_nome} &nbsp;·&nbsp; '
        f'<strong>Specialità:</strong> {spec_nome}'
        f'</div>',
        unsafe_allow_html=True,
    )

    mostra_lavagna_modulo(schieramento)

    if not solo_squadra:
        st.markdown("### 🏆 Torneo & Squadre Partecipanti")
        st.markdown(
            f'<div class="club-card">'
            f'<div class="club-role-label">{d_tor["nome_torneo"]}</div>'
            f'<strong>Formula:</strong> {d_tor["formula"]} ({d_tor["n_squadre"]} squadre) &nbsp;·&nbsp; '
            f'<strong>Rivali:</strong> {d_tor.get("modalita_rivali", "Scelta automatica")}<br>'
            f'<span>{descrivi_struttura_torneo(d_tor["formula"], d_tor["n_squadre"])}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        rivali = ottieni_rivali_configurati(d_tor, d_sr["nome_squadra"])
        if rivali:
            with st.expander(f"Elenco squadre rivali ({len(rivali)} avversarie)", expanded=True):
                df_riv = pd.DataFrame(rivali)[["Squadra", "Modulo", "Stile", "Forza Rosa", "ATT", "DIF", "Ordine"]]
                st.dataframe(df_riv, use_container_width=True, hide_index=True)

    st.markdown("### Staff tecnico e dirigenziale")
    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.markdown(
        f'<div class="club-card"><div class="club-role-label">Allenatore</div><strong>{nome_completo}</strong></div>',
        unsafe_allow_html=True,
    )
    sc2.markdown(
        f'<div class="club-card"><div class="club-role-label">Vice-allenatore</div><strong>{vice_txt}</strong></div>',
        unsafe_allow_html=True,
    )
    sc3.markdown(
        f'<div class="club-card"><div class="club-role-label">Presidente</div><strong>{pres_txt}</strong></div>',
        unsafe_allow_html=True,
    )
    sc4.markdown(
        f'<div class="club-card"><div class="club-role-label">Responsabile</div><strong>{resp_txt}</strong></div>',
        unsafe_allow_html=True,
    )

    rosa_finale = []
    if scheda_ag:
        rosa_finale.append(scheda_ag)
    for gid in d_sr["scelti_ids"]:
        if gid in by_id:
            rosa_finale.append(by_id[gid])

    st.markdown(f"### Rosa della Squadra ({len(rosa_finale)} / 20 giocatori) — Divisa per ruolo")
    if rosa_finale:
        reparti = [
            ("POR", "🧤 Portieri"),
            ("DIF", "🛡️ Difensori"),
            ("CC", "⚙️ Centrocampisti"),
            ("ATT", "⚔️ Attaccanti"),
        ]
        for codice_ruolo, titolo_reparto in reparti:
            giocatori_ruolo = sorted(
                [g for g in rosa_finale if g["Ruolo"] == codice_ruolo],
                key=lambda x: (0 if x["ID"] == 0 else 1, -x["OVR"]),
            )
            st.markdown(f"**{titolo_reparto} ({len(giocatori_ruolo)})**")
            if giocatori_ruolo:
                df_rep = pd.DataFrame(giocatori_ruolo)[["Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto"]]
                st.dataframe(df_rep, use_container_width=True, hide_index=True)
            else:
                st.caption("Nessun giocatore assegnato in questo ruolo.")
    else:
        st.info("Nessun giocatore selezionato nella rosa. Torna indietro per scegliere i giocatori o attivare il completamento automatico.")

    st.markdown("### Mazzo iniziale dell'allenatore")
    st.dataframe(pd.DataFrame(carte), use_container_width=True, hide_index=True)

    mostra_stato_in_fondo("Valori base finali della Squadra", stats, carte)

    st.markdown("")
    if solo_squadra:
        c_b1, c_b2 = st.columns([1, 3])
        with c_b1:
            if st.button("← Modifica Squadra / Rosa"):
                vai_a_step(3)
        with c_b2:
            if st.button("Prosegui al Setting del Torneo →", type="primary"):
                vai_a_step(5)
    else:
        c_start, c_b1, c_b2 = st.columns([2, 1, 1])
        with c_start:
            if st.button("⚽ Avvia Torneo (Pre-Partita) →", type="primary"):
                vai_a_step(7)
        with c_b1:
            if st.button("← Modifica Torneo"):
                vai_a_step(5)
        with c_b2:
            if st.button("🔄 Avvia una nuova RUN da capo"):
                st.session_state.pop("torneo_live_key", None)
                st.session_state.pop("torneo_live", None)
                st.session_state.step = 1
                st.session_state.data_squadra_rosa["scelti_ids"] = []
                st.rerun()
