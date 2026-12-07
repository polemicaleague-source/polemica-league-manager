import pandas as pd
import streamlit as st
from dati_regole import calcola_stato_completo, genera_pool_40
from stile import mostra_stato_in_fondo


def render_step_squadra(vai_a_step):
    st.markdown('<span class="step-badge">Tappa 3 · Squadra, Rosa & Staff</span>', unsafe_allow_html=True)
    st.subheader("Nome della squadra, rosa di 20 giocatori e staff")

    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo
    d_sr = st.session_state.data_squadra_rosa

    _, is_gioc_all, stats_12, carte_12, _ = calcola_stato_completo(d_is, d_tr)

    c_sq, c_btn = st.columns([3, 1])
    with c_sq:
        nome_squadra = st.text_input("Nome della squadra", value=d_sr["nome_squadra"])
    with c_btn:
        st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("🎲 Estrai altro pool (40)"):
            st.session_state.data_squadra_rosa["seed_pool"] = int(d_sr["seed_pool"]) + 1
            st.session_state.data_squadra_rosa["scelti_ids"] = []
            st.rerun()

    nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
    pool_40 = genera_pool_40(
        escludi_nome=nome_puro if is_gioc_all else "",
        seed=int(st.session_state.data_squadra_rosa["seed_pool"]),
    )
    df_pool = pd.DataFrame(pool_40)[
        ["ID", "Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto", "Attitudine Staff", "Skill Staff"]
    ]

    posti_da_scegliere = 19 if is_gioc_all else 20
    if is_gioc_all:
        st.info(
            f"Sei **Giocatore-allenatore**: il tuo profilo è già il **#1** della rosa di **{nome_squadra}**. "
            f"Scegli altri **{posti_da_scegliere}** giocatori dal pool di 40 (ordinati per ruolo: POR, DIF, CC, ATT)."
        )
    else:
        st.info(
            f"Sei **Solo allenatore**: scegli **{posti_da_scegliere}** giocatori dal pool di 40 per **{nome_squadra}** "
            f"(ordinati per ruolo: POR, DIF, CC, ATT)."
        )

    with st.expander("Pool disponibile (40 giocatori ordinati per ruolo: POR, DIF, CC, ATT)", expanded=True):
        st.dataframe(df_pool, use_container_width=True, hide_index=True)

    opzioni_pool = {
        f"#{g['ID']:02d} [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} (ATT {g['ATT']}/DIF {g['DIF']}, Stam {g['Stamina']})": g["ID"]
        for g in pool_40
    }
    label_by_id = {v: k for k, v in opzioni_pool.items()}
    default_labels = [label_by_id[gid] for gid in d_sr["scelti_ids"] if gid in label_by_id][:posti_da_scegliere]

    auto_fill = st.checkbox(
        "Completa automaticamente i posti mancanti con i migliori per Overall",
        value=d_sr["auto_fill"],
    )
    scelti_labels = st.multiselect(
        f"Seleziona i giocatori per la rosa (massimo {posti_da_scegliere})",
        options=list(opzioni_pool.keys()),
        default=default_labels,
        max_selections=posti_da_scegliere,
    )
    scelti_ids = [opzioni_pool[lbl] for lbl in scelti_labels]

    if auto_fill and len(scelti_ids) < posti_da_scegliere:
        mancanti = posti_da_scegliere - len(scelti_ids)
        migliori_rimasti = sorted(
            [g for g in pool_40 if g["ID"] not in scelti_ids],
            key=lambda x: x["OVR"],
            reverse=True,
        )[:mancanti]
        scelti_ids.extend([g["ID"] for g in migliori_rimasti])

    st.markdown("---")
    st.markdown("#### Staff tecnico e dirigenziale (solo tra i giocatori non scelti nella rosa dei 20)")
    restanti_staff = [g for g in pool_40 if g["ID"] not in scelti_ids]
    restanti_ordinati = sorted(restanti_staff, key=lambda x: x["Skill Staff"], reverse=True)

    if len(restanti_ordinati) >= 3:
        opzioni_staff = {
            f"#{g['ID']:02d} {g['Nome']} — Attitudine: {g['Attitudine Staff']} (Skill {g['Skill Staff']})": g["ID"]
            for g in restanti_ordinati
        }
        staff_labels = list(opzioni_staff.keys())

        idx_v = next((i for i, l in enumerate(staff_labels) if opzioni_staff[l] == d_sr["vice_id"]), 0)
        c_v, c_p, c_r = st.columns(3)
        with c_v:
            vice_lbl = st.selectbox("Vice-allenatore", staff_labels, index=idx_v)
        pres_opts = [l for l in staff_labels if l != vice_lbl]
        idx_p = next((i for i, l in enumerate(pres_opts) if opzioni_staff[l] == d_sr["pres_id"]), 0)
        with c_p:
            pres_lbl = st.selectbox("Presidente", pres_opts, index=idx_p)
        resp_opts = [l for l in pres_opts if l != pres_lbl]
        idx_r = next((i for i, l in enumerate(resp_opts) if opzioni_staff[l] == d_sr["resp_id"]), 0)
        with c_r:
            resp_lbl = st.selectbox("Responsabile", resp_opts, index=idx_r)

        vice_id = opzioni_staff[vice_lbl]
        pres_id = opzioni_staff[pres_lbl]
        resp_id = opzioni_staff[resp_lbl]
    else:
        st.warning("Lascia almeno 3 giocatori fuori dalla rosa dei 20 per poter assegnare tutto lo staff.")
        vice_id = pres_id = resp_id = None

    mostra_stato_in_fondo("Stato base e mazzo di inizio RUN", stats_12, carte_12)

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Indietro"):
            vai_a_step(2)
    with col_next:
        if st.button("Conferma e visualizza la Squadra completa →", type="primary"):
            st.session_state.data_squadra_rosa = {
                "nome_squadra": nome_squadra.strip() or "Polemica Team",
                "seed_pool": int(st.session_state.data_squadra_rosa["seed_pool"]),
                "scelti_ids": scelti_ids,
                "auto_fill": auto_fill,
                "vice_id": vice_id,
                "pres_id": pres_id,
                "resp_id": resp_id,
            }
            vai_a_step(4)
