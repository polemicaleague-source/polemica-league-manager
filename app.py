import streamlit as st
from dati_regole import IDEE, MODULI, SPECIALITA, TATTICHE, calcola_stato_completo
from disponibilita_pre_partita import render_disponibilita_pre_partita
from riepilogo import render_riepilogo
from step_squadra import render_step_squadra
from step_torneo import render_step_torneo
from stile import applica_stile_calcistico, mostra_banner_stadio, mostra_carta_generata, mostra_stato_in_fondo
from torneo_live import render_pre_partita_torneo

st.set_page_config(
    page_title="Polemica League Manager",
    page_icon="⚽",
    layout="wide",
)

applica_stile_calcistico()

if "step" not in st.session_state:
    st.session_state.step = 1
if "data_identita_stile" not in st.session_state:
    st.session_state.data_identita_stile = {
        "nome": "Massimiliano",
        "cognome": "Chirico",
        "soprannome": "",
        "mod_label": list(MODULI.keys())[0],
        "idea_label": list(IDEE.keys())[0],
    }
if "data_tattica_ruolo" not in st.session_state:
    st.session_state.data_tattica_ruolo = {
        "tatt_label": list(TATTICHE.keys())[0],
        "spec_label": list(SPECIALITA.keys())[0],
        "ruolo_run": "Giocatore-allenatore (doppio ruolo, -1.5 Ordine, scheda #1 in rosa)",
        "ruolo_campo": "DIF",
    }
if "data_squadra_rosa" not in st.session_state:
    st.session_state.data_squadra_rosa = {
        "nome_squadra": "Polemica Team",
        "seed_pool": 2026,
        "scelti_ids": [],
        "auto_fill": False,
        "vice_id": None,
        "pres_id": None,
        "resp_id": None,
    }
if "data_torneo" not in st.session_state:
    st.session_state.data_torneo = {
        "nome_torneo": "Polemica League — Stagione 3",
        "formula": "Campionato + Playoff finali",
        "n_squadre": 8,
        "modalita_rivali": "Scelta automatica",
        "rivali_manuali": [],
        "auto_completa_rivali": True,
        "seed_rivali": 2026,
    }


def vai_a_step(n):
    st.session_state.step = n
    st.rerun()


mostra_banner_stadio()

step_labels = {
    1: "Step 1 di 8 · Identità, Modulo e Idea di gioco",
    2: "Step 2 di 8 · Tattica, Specialità e Ruolo",
    3: "Step 3 di 8 · Squadra, Rosa e Staff",
    4: "Step 4 di 8 · Riepilogo Squadra",
    5: "Step 5 di 8 · Setting del Torneo",
    6: "Step 6 di 8 · Riepilogo Completo RUN",
    7: "Step 7 di 8 · Pre-Partita & Torneo Live",
    8: "Step 8 di 8 · Disponibilità Pre-Partita",
}
st.progress(
    min(st.session_state.step, 8) / 8,
    text=step_labels.get(st.session_state.step, "Matchday · Partita a Blocchi"),
)

if st.session_state.step == 1:
    st.markdown('<span class="step-badge">Identità & Stile Base</span>', unsafe_allow_html=True)
    st.subheader("Chi sei e che stile di base vuoi dare alla RUN")

    st.markdown(
        """
        <div class="legend-box">
            <strong>Cosa significano i parametri di squadra:</strong><br>
            • <strong>ATT:</strong> spinta offensiva e capacità di creare pericoli quando attacchi.<br>
            • <strong>DIF:</strong> solidità difensiva e tenuta quando subisci l'iniziativa avversaria.<br>
            • <strong>Consumo / azione:</strong> quanta fatica extra pesa ad azione (valori positivi consumano più fiato, valori negativi lo risparmiano).<br>
            • <strong>Ordine:</strong> lucidità della squadra, efficacia nei cambi e tenuta nei momenti caldi.
        </div>
        """,
        unsafe_allow_html=True,
    )

    d_is = st.session_state.data_identita_stile
    c1, c2, c3 = st.columns(3)
    with c1:
        nome = st.text_input("Nome", value=d_is["nome"])
    with c2:
        cognome = st.text_input("Cognome", value=d_is["cognome"])
    with c3:
        soprannome = st.text_input("Soprannome (opzionale)", value=d_is["soprannome"])

    mod_label = st.selectbox(
        "Modulo di riferimento",
        list(MODULI.keys()),
        index=list(MODULI.keys()).index(d_is["mod_label"]),
    )
    _, bm, cm = MODULI[mod_label]
    mostra_carta_generata(cm)

    idea_label = st.selectbox(
        "Idea di gioco",
        list(IDEE.keys()),
        index=list(IDEE.keys()).index(d_is["idea_label"]),
    )
    bi, ci = IDEE[idea_label]
    mostra_carta_generata(ci)

    stats_parziali = {k: round(bm[k] + bi[k], 2) for k in ["att", "dif", "consumo", "ordine"]}
    mostra_stato_in_fondo("Stato base parziale (dopo Modulo e Idea di gioco)", stats_parziali, [cm, ci])

    st.markdown("")
    if st.button("Prosegui a Tattica, Specialità e Ruolo →", type="primary"):
        st.session_state.data_identita_stile = {
            "nome": nome.strip() or "Massimiliano",
            "cognome": cognome.strip() or "Chirico",
            "soprannome": soprannome.strip(),
            "mod_label": mod_label,
            "idea_label": idea_label,
        }
        vai_a_step(2)

elif st.session_state.step == 2:
    st.markdown('<span class="step-badge">Tattica, Specialità & Ruolo</span>', unsafe_allow_html=True)
    st.subheader("Come vuoi giocare la gara e qual è il tuo ruolo")

    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo

    tatt_label = st.selectbox(
        "Tattica",
        list(TATTICHE.keys()),
        index=list(TATTICHE.keys()).index(d_tr["tatt_label"]),
    )
    _, ct = TATTICHE[tatt_label]
    mostra_carta_generata(ct)

    spec_label = st.selectbox(
        "Specialità",
        list(SPECIALITA.keys()),
        index=list(SPECIALITA.keys()).index(d_tr["spec_label"]),
    )
    _, cs = SPECIALITA[spec_label]
    mostra_carta_generata(cs)

    ruolo_options = [
        "Giocatore-allenatore (doppio ruolo, -1.5 Ordine, scheda #1 in rosa)",
        "Solo allenatore (+3.0 Ordine, +1 carta extra)",
    ]
    ruolo_run = st.radio(
        "Ruolo nella RUN",
        ruolo_options,
        index=ruolo_options.index(d_tr["ruolo_run"]),
    )

    is_gioc_all = ruolo_run.startswith("Giocatore-allenatore")
    ruolo_campo = d_tr["ruolo_campo"]
    if is_gioc_all:
        ruoli_campo = ["ATT", "CC", "DIF", "POR"]
        ruolo_campo = st.selectbox(
            "Ruolo in campo (#1 in rosa)",
            ruoli_campo,
            index=ruoli_campo.index(ruolo_campo),
        )

    _, _, stats_12, carte_12, scheda_ag = calcola_stato_completo(
        d_is,
        {
            "tatt_label": tatt_label,
            "spec_label": spec_label,
            "ruolo_run": ruolo_run,
            "ruolo_campo": ruolo_campo,
        },
    )
    for c in carte_12[4:]:
        mostra_carta_generata(c)

    if scheda_ag:
        st.info(
            f"**Scheda stimata #1 in rosa:** {scheda_ag['Nome']} · **{scheda_ag['Ruolo']}** · "
            f"ATT {scheda_ag['ATT']} / DIF {scheda_ag['DIF']} / OVR {scheda_ag['OVR']} · Stamina {scheda_ag['Stamina']}"
        )

    mostra_stato_in_fondo("Stato base aggiornato e mazzo accumulato", stats_12, carte_12)

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Indietro"):
            vai_a_step(1)
    with col_next:
        if st.button("Prosegui a Squadra, Rosa e Staff →", type="primary"):
            st.session_state.data_tattica_ruolo = {
                "tatt_label": tatt_label,
                "spec_label": spec_label,
                "ruolo_run": ruolo_run,
                "ruolo_campo": ruolo_campo,
            }
            vai_a_step(3)

elif st.session_state.step == 3:
    render_step_squadra(vai_a_step)

elif st.session_state.step == 4:
    render_riepilogo(vai_a_step, solo_squadra=True)

elif st.session_state.step == 5:
    render_step_torneo(vai_a_step)

elif st.session_state.step == 6:
    render_riepilogo(vai_a_step, solo_squadra=False)

elif st.session_state.step == 7:
    render_pre_partita_torneo(vai_a_step)

elif st.session_state.step == 9:
    render_partita_a_blocchi(vai_a_step)

else:
    render_disponibilita_pre_partita(vai_a_step)
