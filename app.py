import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Polemica League Manager — Setup Run",
    page_icon="⚽",
    layout="wide",
)

NOMI_POLEMICA_75 = [
    "Giuseppe Turco", "Pompeo Leo", "Alberto Maglie", "Alberto Scarafile",
    "Alessandro Costantino", "Alessandro d'Ambrosio", "Alessio Donatiello", "Alessio Ignes",
    "Alessio Piro", "Andrea Chirico", "Andrea Cinieri", "Andrea Mazzarino",
    "Angelo Pastorelli", "Antonio Cionfoli", "Antonio Mustich", "Bakary Fatty",
    "Biagio Bruno", "Carmine Andriulo", "Cosimo Galiano", "Daniele Pichero",
    "Dario Flora", "Davide Mancino", "Domenico De Milato", "Domenico Scarafile",
    "Donato Carriero", "Filippo Chirico", "Flavio Caniglia", "Foday Drammeh",
    "Francesco Urgesi", "Gabriele Chiari", "Gabriele Corvino", "Gianmarco Camarda",
    "Gianni Di Punzio", "Gianni Rossini", "Giovanni Anzilotti", "Giovanni Schifone",
    "Giovanni Scialpi", "Giuseppe Fanelli", "Giuseppe Luparelli", "Giuseppe Piro",
    "Ivan Meo", "Luca Giancola", "Luigi Ciciriello", "Luigi Mangia",
    "Luigi Memmola", "Marco Carella", "Marco di Coste", "Massimiliano Chirico",
    "Matteo Carlucci", "Matteo Costantino", "Matteo Rodia", "Michele Chirico",
    "Mickey Argentina", "Mino Donatiello", "Nicola Delli Santi", "Nicolò Epifani",
    "Oronzo Camarda", "Paolo Scarafile", "Pierluigi Itta", "Piero Bungaro",
    "Piero Neve", "Piero Quaranta", "Piervito Laterza", "Riccardo Mascia",
    "Rocco Semeraro", "Rosario Magazzino", "Samuel Altavilla", "Sandro Galasso",
    "Tommaso Urgesi", "Umberto Notaro", "Valerio Tursi", "Vanni Capuano",
    "Vincenzo Carlucci", "Vincenzo Donatiello", "Vincenzo Galiano"
]

ORDINE_RUOLI = {"POR": 0, "DIF": 1, "CC": 2, "ATT": 3}

MODULI = {
    "3-2-1 — Standard (3 DIF, 2 CC, 1 ATT | +1.5 Ordine, +1.0 DIF | -1.0 ATT)": (
        "3-2-1",
        {"att": -1.0, "dif": 1.0, "consumo": 0.0, "ordine": 1.5},
        {"nome": "Standard 3-2-1", "famiglia": "Modulo", "effetto": "+5 DIF e +2 Ordine per 1 azione", "costo": 0.2, "momento": "Difesa"},
    ),
    "2-3-1 — Palleggio e Mezzali (2 DIF, 3 CC, 1 ATT | +2.0 ATT, +1.5 Ordine | -1.5 DIF, +0.04 cons/az)": (
        "2-3-1",
        {"att": 2.0, "dif": -1.5, "consumo": 0.04, "ordine": 1.5},
        {"nome": "Catena Centrale", "famiglia": "Modulo", "effetto": "+6 ATT sulle verticalizzazioni per 1 azione", "costo": 0.3, "momento": "Attacco"},
    ),
    "3-1-2 — Doppia Punta (3 DIF, 1 CC, 2 ATT | +2.5 ATT, +1.0 DIF | -1.5 Ordine, +0.05 cons/az)": (
        "3-1-2",
        {"att": 2.5, "dif": 1.0, "consumo": 0.05, "ordine": -1.5},
        {"nome": "Due Punte", "famiglia": "Modulo", "effetto": "+7 ATT negli ultimi metri per 1 azione", "costo": 0.4, "momento": "Attacco"},
    ),
    "2-2-2 — Speculare (2 DIF, 2 CC, 2 ATT | +2.0 ATT, +1.0 DIF | -1.0 Ordine)": (
        "2-2-2",
        {"att": 2.0, "dif": 1.0, "consumo": 0.0, "ordine": -1.0},
        {"nome": "Scambio 2-2-2", "famiglia": "Modulo", "effetto": "+5.5 ATT e mobilità fasce per 1 azione", "costo": 0.3, "momento": "A scelta"},
    ),
    "1-2-3 — Terzo Tempo al Bar (1 DIF, 2 CC, 3 ATT | +4.5 ATT | -4.0 DIF, -2.5 Ordine, +0.12 cons/az)": (
        "1-2-3",
        {"att": 4.5, "dif": -4.0, "consumo": 0.12, "ordine": -2.5},
        {"nome": "Tutti Avanti", "famiglia": "Modulo", "effetto": "+9 ATT per 1 azione (rischio alto)", "costo": 0.6, "momento": "Assalto"},
    ),
    "4-1-1 — Pullman 'Zero Alibi' (4 DIF, 1 CC, 1 ATT | +4.0 DIF, +2.0 Ordine | -3.0 ATT)": (
        "4-1-1",
        {"att": -3.0, "dif": 4.0, "consumo": 0.0, "ordine": 2.0},
        {"nome": "Saracinesca", "famiglia": "Modulo", "effetto": "+7 DIF per 1 azione", "costo": 0.3, "momento": "Difesa"},
    ),
}

IDEE = {
    "Palla a terra e triangoli (+0.5 ATT, +1.5 Ordine, -0.05 cons/az)": (
        {"att": 0.5, "dif": 0.0, "consumo": -0.05, "ordine": 1.5},
        {"nome": "Triangoli Stretti", "famiglia": "Idea di gioco", "effetto": "+6 ATT e controllo per 1 azione", "costo": 0.3, "momento": "A scelta"},
    ),
    "Verticale sulle fasce (+1.0 ATT, +0.06 cons/az)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.06, "ordine": 0.0},
        {"nome": "Taglio Esterno", "famiglia": "Idea di gioco", "effetto": "+6.5 ATT sulle fasce per 1 azione", "costo": 0.4, "momento": "A scelta"},
    ),
    "Giro palla 'Fai correre loro' (+1.0 DIF, +2.0 Ordine, -0.08 cons/az)": (
        {"att": 0.0, "dif": 1.0, "consumo": -0.08, "ordine": 2.0},
        {"nome": "Rondo Gestione", "famiglia": "Idea di gioco", "effetto": "+5 DIF per spezzare il ritmo per 1 azione", "costo": 0.2, "momento": "A scelta"},
    ),
    "Palla lunga 'Arrangiati davanti' (+1.5 ATT, -1.5 Ordine, +0.05 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.05, "ordine": -1.5},
        {"nome": "Lancione Pivot", "famiglia": "Idea di gioco", "effetto": "+7 ATT diretto per 1 azione", "costo": 0.4, "momento": "A scelta"},
    ),
    "Scambi rapidi a uno-due (+1.5 ATT, +1.0 Ordine, +0.05 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.05, "ordine": 1.0},
        {"nome": "Uno-Due Rapido", "famiglia": "Idea di gioco", "effetto": "+6.5 ATT nello stretto per 1 azione", "costo": 0.35, "momento": "A scelta"},
    ),
    "Sponda sul pivot e appoggio (+0.5 ATT, +1.0 DIF, +1.5 Ordine, -0.04 cons/az)": (
        {"att": 0.5, "dif": 1.0, "consumo": -0.04, "ordine": 1.5},
        {"nome": "Sponda e Scarico", "famiglia": "Idea di gioco", "effetto": "+6 ATT o DIF su appoggio per 1 azione", "costo": 0.3, "momento": "A scelta"},
    ),
}

TATTICHE = {
    "Contropiede fulmineo (+1.5 ATT, +0.08 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.08, "ordine": 0.0},
        {"nome": "Ripartenza Letale", "famiglia": "Tattica", "effetto": "+8 ATT dopo recupero per 1 azione", "costo": 0.5, "momento": "Dopo recupero"},
    ),
    "Pressing a ondate (+1.5 DIF, +0.12 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": 0.12, "ordine": 0.0},
        {"nome": "Ondata Pressing", "famiglia": "Tattica", "effetto": "+7 DIF per forzare errore per 1 azione", "costo": 0.5, "momento": "Non possesso"},
    ),
    "Blocco basso e pulizia (+2.0 DIF, +1.5 Ordine, -0.05 cons/az)": (
        {"att": 0.0, "dif": 2.0, "consumo": -0.05, "ordine": 1.5},
        {"nome": "Muro Basso", "famiglia": "Tattica", "effetto": "+6 DIF e ordine per 1 azione", "costo": 0.2, "momento": "Difesa bassa"},
    ),
    "Marcatura stretta e caos (+1.5 DIF, -1.5 Ordine, +0.10 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": 0.10, "ordine": -1.5},
        {"nome": "Francobollo", "famiglia": "Tattica", "effetto": "+6.5 DIF su uomo chiave per 1 azione", "costo": 0.4, "momento": "Su uomo chiave"},
    ),
    "Ripartenza diretta sul portiere (+2.0 ATT, -1.0 Ordine, +0.06 cons/az)": (
        {"att": 2.0, "dif": 0.0, "consumo": 0.06, "ordine": -1.0},
        {"nome": "Lancio Veloce", "famiglia": "Tattica", "effetto": "+7.5 ATT in campo aperto per 1 azione", "costo": 0.35, "momento": "Ripresa dal basso"},
    ),
    "Copertura preventiva e densità (+1.5 DIF, +1.5 Ordine, -0.03 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": -0.03, "ordine": 1.5},
        {"nome": "Densità Centrale", "famiglia": "Tattica", "effetto": "+6 DIF e copertura transizioni per 1 azione", "costo": 0.25, "momento": "Fase difensiva"},
    ),
}

SPECIALITA = {
    "Palle inattive studiate (+1.0 ATT, +1.0 Ordine)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.0, "ordine": 1.0},
        {"nome": "Schema su Fermo", "famiglia": "Specialità", "effetto": "+7.5 ATT su palla inattiva per 1 azione", "costo": 0.2, "momento": "Palla inattiva"},
    ),
    "Cambio marcia nel finale (+1.0 ATT, +0.05 cons/az)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.05, "ordine": 0.0},
        {"nome": "Sprint Finale", "famiglia": "Specialità", "effetto": "+8 ATT nell'ultimo quarto per 1 azione", "costo": 0.5, "momento": "Ultimo quarto"},
    ),
    "Calma sotto pressione (+1.0 DIF, +2.5 Ordine)": (
        {"att": 0.0, "dif": 1.0, "consumo": 0.0, "ordine": 2.5},
        {"nome": "Testa Fredda", "famiglia": "Specialità", "effetto": "+6 DIF nei momenti caldi per 1 azione", "costo": 0.2, "momento": "Momento caldo"},
    ),
    "Rotazione lampo (+2.5 Ordine, -0.04 cons/az)": (
        {"att": 0.0, "dif": 0.0, "consumo": -0.04, "ordine": 2.5},
        {"nome": "Cambio Lampo", "famiglia": "Specialità", "effetto": "+5.5 DIF/ritmo dopo cambio per 1 azione", "costo": 0.2, "momento": "Dopo cambio"},
    ),
    "Pressione sulle rimesse (+1.5 ATT, +0.06 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.06, "ordine": 0.0},
        {"nome": "Morso su Rimessa", "famiglia": "Specialità", "effetto": "+7 ATT su recupero alto per 1 azione", "costo": 0.35, "momento": "Rimessa laterale"},
    ),
    "Gestione del vantaggio (+1.0 DIF, +2.0 Ordine, -0.05 cons/az)": (
        {"att": 0.0, "dif": 1.0, "consumo": -0.05, "ordine": 2.0},
        {"nome": "Controllo Gara", "famiglia": "Specialità", "effetto": "+6 DIF per gestire il vantaggio per 1 azione", "costo": 0.2, "momento": "In vantaggio"},
    ),
}


def calcola_overall(ruolo, att, dif):
    if ruolo == "POR":
        return round(dif * 0.85 + att * 0.15, 1)
    if ruolo == "DIF":
        return round(dif * 0.65 + att * 0.35, 1)
    if ruolo == "ATT":
        return round(att * 0.65 + dif * 0.35, 1)
    return round((att + dif) / 2, 1)


@st.cache_data
def genera_pool_40(escludi_nome="", seed=2026):
    rng = random.Random(seed)
    unici = list(dict.fromkeys(NOMI_POLEMICA_75))
    candidati = [n for n in unici if n.lower() != escludi_nome.lower()]
    rng.shuffle(candidati)
    scelti_40 = candidati[:40]

    ruoli_40 = ["POR"] * 4 + ["DIF"] * 12 + ["CC"] * 12 + ["ATT"] * 12
    rng.shuffle(ruoli_40)

    tratti_catalogo = [
        ("Nessuno", "—"),
        ("Tiro a giro", "Individuale"),
        ("Strappo in fascia", "Individuale"),
        ("Pressing feroce", "Corale"),
        ("Inserimento col contagiri", "Corale"),
    ]
    ruoli_staff_possibili = ["Vice-allenatore", "Presidente", "Responsabile", "Nessuna"]

    grezzi = []
    for nome, ruolo in zip(scelti_40, ruoli_40):
        if ruolo == "POR":
            att, dif = rng.randint(32, 46), rng.randint(68, 86)
        elif ruolo == "DIF":
            att, dif = rng.randint(48, 74), rng.randint(66, 87)
        elif ruolo == "CC":
            att, dif = rng.randint(62, 84), rng.randint(60, 82)
        else:
            att, dif = rng.randint(70, 89), rng.randint(42, 68)

        stam_max = rng.choice([7.5, 8.0, 8.5, 8.5, 9.0, 9.5])
        tratto, tipo_tr = rng.choice(tratti_catalogo)
        r_staff = rng.choice(ruoli_staff_possibili)
        s_staff = rng.randint(45, 58) if r_staff == "Nessuna" else rng.randint(60, 90)
        ovr = calcola_overall(ruolo, att, dif)

        grezzi.append(
            {
                "Nome": nome,
                "Ruolo": ruolo,
                "ATT": att,
                "DIF": dif,
                "OVR": ovr,
                "Stamina": stam_max,
                "Tratto": tratto,
                "Tipo Tratto": tipo_tr,
                "Attitudine Staff": r_staff,
                "Skill Staff": s_staff,
            }
        )

    grezzi.sort(key=lambda g: (ORDINE_RUOLI[g["Ruolo"]], -g["OVR"], g["Nome"]))
    for idx, g in enumerate(grezzi, start=1):
        g["ID"] = idx
    return grezzi


st.title("⚽ Polemica League Manager — Setup della Run (1A + 1B + 1C)")
st.caption("Prototipo interattivo: configura identità, stile di gioco, rosa da 20 giocatori e staff tecnico.")

tab_1a, tab_1b, tab_1c, tab_riep = st.tabs([
    "1A · Identità & Stile Base",
    "1B · Tattica & Ruolo",
    "1C · Squadra, Rosa (20) & Staff",
    "📋 Riepilogo Run",
])

# ---------------- TAB 1A ----------------
with tab_1a:
    st.subheader("Fase 1A — Identità, Modulo e Idea di Gioco")
    col1, col2, col3 = st.columns(3)
    with col1:
        nome = st.text_input("Nome", value="Massimiliano")
    with col2:
        cognome = st.text_input("Cognome", value="Chirico")
    with col3:
        soprannome = st.text_input("Soprannome (opzionale)", value="")

    mod_label = st.selectbox("1. Modulo di riferimento", list(MODULI.keys()))
    idea_label = st.selectbox("2. Idea di gioco", list(IDEE.keys()))

# ---------------- TAB 1B ----------------
with tab_1b:
    st.subheader("Fase 1B — Tattica, Specialità e Ruolo nella Run")
    tatt_label = st.selectbox("3. Tattica", list(TATTICHE.keys()))
    spec_label = st.selectbox("4. Specialità", list(SPECIALITA.keys()))

    ruolo_run = st.radio(
        "5. Come imposti il tuo ruolo nella run?",
        [
            "Solo allenatore (+3.0 Ordine, +1 carta extra)",
            "Giocatore-allenatore (doppio ruolo, -1.5 Ordine, scheda #1 in rosa)",
        ],
    )
    is_gioc_all = ruolo_run.startswith("Giocatore-allenatore")
    ruolo_campo = "DIF"
    if is_gioc_all:
        ruolo_campo = st.selectbox("Scegli il tuo ruolo in campo (#1 in rosa)", ["ATT", "CC", "DIF", "POR"], index=2)

# Calcolo cumulativo 1A + 1B
schieramento, base_m, carta_m = MODULI[mod_label]
base_i, carta_i = IDEE[idea_label]
base_t, carta_t = TATTICHE[tatt_label]
base_s, carta_s = SPECIALITA[spec_label]

stats = {
    k: round(base_m[k] + base_i[k] + base_t[k] + base_s[k], 2)
    for k in ["att", "dif", "consumo", "ordine"]
}
carte = [carta_m, carta_i, carta_t, carta_s]

if not is_gioc_all:
    stats["ordine"] = round(stats["ordine"] + 3.0, 2)
    carte.append({"nome": "Guida Bordo Campo", "famiglia": "Specialità", "effetto": "+5 ATT o DIF leggendo il match", "costo": 0.1, "momento": "Lettura gara"})
    carte.append({"nome": "Lettura Allenatore", "famiglia": "Specialità", "effetto": "Carta extra: +6.5 ATT o DIF in 1 azione", "costo": 0.1, "momento": "1x match"})
else:
    stats["ordine"] = round(stats["ordine"] - 1.5, 2)
    carte.append({"nome": "Voce in Campo", "famiglia": "Specialità", "effetto": "+6 ATT trascinando i compagni per 1 azione", "costo": 0.4, "momento": "In campo"})

scheda_ag = None
if is_gioc_all:
    att_ag = int(max(45, min(90, 70 + stats["att"] * 1.5)))
    dif_ag = int(max(45, min(90, 70 + stats["dif"] * 1.5)))
    if ruolo_campo == "ATT":
        att_ag = max(att_ag, 76)
    elif ruolo_campo == "DIF":
        dif_ag = max(dif_ag, 76)
    elif ruolo_campo == "POR":
        dif_ag = max(dif_ag, 78)
        att_ag = min(att_ag, 42)
    stam_ag = 9.5 if stats["consumo"] >= 0.12 else (9.0 if stats["consumo"] >= 0.04 else (8.0 if stats["ordine"] >= 4.0 else 8.5))
    etichetta_ag = f"{nome} '{soprannome}' {cognome}".strip() if soprannome else f"{nome} {cognome}".strip()
    scheda_ag = {
        "ID": 0,
        "Nome": f"{etichetta_ag} [ALL-GIOC]",
        "Ruolo": ruolo_campo,
        "ATT": att_ag,
        "DIF": dif_ag,
        "OVR": calcola_overall(ruolo_campo, att_ag, dif_ag),
        "Stamina": stam_ag,
        "Tratto": "Strappo in fascia",
        "Tipo Tratto": "Individuale",
        "Attitudine Staff": "Allenatore",
        "Skill Staff": 85,
    }

# ---------------- TAB 1C ----------------
with tab_1c:
    st.subheader("Fase 1C — Nome Squadra, Rosa (20) e Staff")
    nome_squadra = st.text_input("Nome della squadra", value="Polemica Team")

    col_seed, _ = st.columns([1, 3])
    with col_seed:
        seed_pool = st.number_input("Seed estrazione pool (cambia i 40 estratti)", min_value=1, max_value=99999, value=2026)

    nome_puro = f"{nome} {cognome}".strip()
    pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(seed_pool))
    df_pool = pd.DataFrame(pool_40)[["ID", "Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto", "Attitudine Staff", "Skill Staff"]]

    posti_da_scegliere = 19 if is_gioc_all else 20
    if is_gioc_all:
        st.info(f"Sei **Giocatore-allenatore**: il tuo profilo è già il **#1** della rosa di **{nome_squadra}**. Seleziona altri **{posti_da_scegliere}** giocatori dal pool di 40.")
    else:
        st.info(f"Sei **Solo allenatore**: seleziona **{posti_da_scegliere}** giocatori dal pool di 40 per **{nome_squadra}**.")

    with st.expander("Visualizza tabella completa del pool di 40 giocatori (ordinati per ruolo)", expanded=True):
        st.dataframe(df_pool, use_container_width=True, hide_index=True)

    opzioni_pool = {
        f"#{g['ID']:02d} [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} (ATT {g['ATT']}/DIF {g['DIF']}, Stam {g['Stamina']}) | Staff: {g['Attitudine Staff']} ({g['Skill Staff']})": g["ID"]
        for g in pool_40
    }

    auto_fill = st.checkbox("Completa automaticamente i posti mancanti con i migliori per Overall", value=False)
    scelti_labels = st.multiselect(
        f"Scegli i giocatori per la rosa (massimo {posti_da_scegliere})",
        options=list(opzioni_pool.keys()),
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

    rosa_finale = []
    if scheda_ag:
        rosa_finale.append(scheda_ag)
    rosa_finale.extend([g for g in pool_40 if g["ID"] in scelti_ids])
    rosa_finale.sort(key=lambda g: (0 if g["ID"] == 0 else 1, ORDINE_RUOLI[g["Ruolo"]], -g["OVR"]))

    st.markdown("---")
    st.markdown("### Composizione Staff (scelto esclusivamente tra i restanti del pool)")
    restanti_staff = [g for g in pool_40 if g["ID"] not in scelti_ids]
    restanti_ordinati = sorted(restanti_staff, key=lambda x: x["Skill Staff"], reverse=True)
    opzioni_staff = {
        f"#{g['ID']:02d} {g['Nome']} — Attitudine: {g['Attitudine Staff']} (Skill {g['Skill Staff']})": g["ID"]
        for g in restanti_ordinati
    }

    c_v, c_p, c_r = st.columns(3)
    with c_v:
        vice_lbl = st.selectbox("Vice-allenatore", list(opzioni_staff.keys()), index=0)
    with c_p:
        pres_opts = [k for k in opzioni_staff.keys() if k != vice_lbl]
        pres_lbl = st.selectbox("Presidente", pres_opts, index=0)
    with c_r:
        resp_opts = [k for k in pres_opts if k != pres_lbl]
        resp_lbl = st.selectbox("Responsabile", resp_opts, index=0)

# ---------------- TAB RIEPILOGO ----------------
with tab_riep:
    st.subheader(f"Riepilogo Run — {nome_squadra}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Base ATT", f"{stats['att']:+.1f}")
    m2.metric("Base DIF", f"{stats['dif']:+.1f}")
    m3.metric("Consumo / azione", f"{stats['consumo']:+.2f}")
    m4.metric("Ordine Squadra", f"{stats['ordine']:+.1f}")

    st.markdown(f"**Allenatore:** {nome} {cognome}" + (f" ('{soprannome}')" if soprannome else "") + f" · **Modulo:** {schieramento}")
    st.markdown(f"**Staff tecnico:** Vice-allenatore: *{vice_lbl.split(' — ')[0]}* | Presidente: *{pres_lbl.split(' — ')[0]}* | Responsabile: *{resp_lbl.split(' — ')[0]}*")

    st.markdown("#### Mazzo base dell'allenatore")
    st.dataframe(pd.DataFrame(carte), use_container_width=True, hide_index=True)

    st.markdown(f"#### Rosa selezionata ({len(rosa_finale)}/{20} giocatori)")
    if len(rosa_finale) < 20:
        st.warning(f"Hai selezionato {len(rosa_finale)} giocatori su 20. Torna nella scheda **1C** per completare la rosa (oppure spunta il completamento automatico).")
    df_rosa = pd.DataFrame(rosa_finale)[["ID", "Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto"]]
    st.dataframe(df_rosa, use_container_width=True, hide_index=True)
