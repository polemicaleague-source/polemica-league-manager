import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Polemica League Manager",
    page_icon="⚽",
    layout="wide",
)

st.markdown(
    """
    <style>
        .main .block-container {
            max-width: 1080px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .hero-box {
            background: linear-gradient(135deg, #111827 0%, #1f2937 100%);
            color: #f9fafb;
            padding: 1.5rem 1.8rem;
            border-radius: 14px;
            border: 1px solid #374151;
            margin-bottom: 1.25rem;
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
        }
        .hero-sub {
            color: #d1d5db;
            font-size: 0.98rem;
            margin: 0;
        }
        .step-badge {
            display: inline-block;
            background: #2563eb;
            color: #ffffff;
            font-weight: 600;
            font-size: 0.8rem;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
            letter-spacing: 0.02em;
        }
        .legend-box {
            background-color: #f1f5f9;
            border-left: 4px solid #2563eb;
            border-radius: 8px;
            padding: 0.9rem 1.15rem;
            margin-bottom: 1.1rem;
            font-size: 0.94rem;
        }
        .card-item {
            background-color: #f8fafc;
            border: 1px solid #cbd5e1;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-bottom: 0.55rem;
        }
        div[data-testid="stMetric"] {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            padding: 0.75rem 1rem;
            border-radius: 10px;
        }
    </style>
    """,
    unsafe_allow_html=True,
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
        {"Nome Carta": "Standard 3-2-1", "Famiglia": "Modulo", "Momento": "Difesa", "Effetto": "+5 DIF e +2 Ordine per 1 azione", "Costo Stam": 0.2},
    ),
    "2-3-1 — Palleggio e Mezzali (2 DIF, 3 CC, 1 ATT | +2.0 ATT, +1.5 Ordine | -1.5 DIF, +0.04 cons/az)": (
        "2-3-1",
        {"att": 2.0, "dif": -1.5, "consumo": 0.04, "ordine": 1.5},
        {"Nome Carta": "Catena Centrale", "Famiglia": "Modulo", "Momento": "Attacco", "Effetto": "+6 ATT sulle verticalizzazioni per 1 azione", "Costo Stam": 0.3},
    ),
    "3-1-2 — Doppia Punta (3 DIF, 1 CC, 2 ATT | +2.5 ATT, +1.0 DIF | -1.5 Ordine, +0.05 cons/az)": (
        "3-1-2",
        {"att": 2.5, "dif": 1.0, "consumo": 0.05, "ordine": -1.5},
        {"Nome Carta": "Due Punte", "Famiglia": "Modulo", "Momento": "Attacco", "Effetto": "+7 ATT negli ultimi metri per 1 azione", "Costo Stam": 0.4},
    ),
    "2-2-2 — Speculare (2 DIF, 2 CC, 2 ATT | +2.0 ATT, +1.0 DIF | -1.0 Ordine)": (
        "2-2-2",
        {"att": 2.0, "dif": 1.0, "consumo": 0.0, "ordine": -1.0},
        {"Nome Carta": "Scambio 2-2-2", "Famiglia": "Modulo", "Momento": "A scelta", "Effetto": "+5.5 ATT e mobilità fasce per 1 azione", "Costo Stam": 0.3},
    ),
    "1-2-3 — Terzo Tempo al Bar (1 DIF, 2 CC, 3 ATT | +4.5 ATT | -4.0 DIF, -2.5 Ordine, +0.12 cons/az)": (
        "1-2-3",
        {"att": 4.5, "dif": -4.0, "consumo": 0.12, "ordine": -2.5},
        {"Nome Carta": "Tutti Avanti", "Famiglia": "Modulo", "Momento": "Assalto", "Effetto": "+9 ATT per 1 azione (rischio alto)", "Costo Stam": 0.6},
    ),
    "4-1-1 — Pullman 'Zero Alibi' (4 DIF, 1 CC, 1 ATT | +4.0 DIF, +2.0 Ordine | -3.0 ATT)": (
        "4-1-1",
        {"att": -3.0, "dif": 4.0, "consumo": 0.0, "ordine": 2.0},
        {"Nome Carta": "Saracinesca", "Famiglia": "Modulo", "Momento": "Difesa", "Effetto": "+7 DIF per 1 azione", "Costo Stam": 0.3},
    ),
}

IDEE = {
    "Palla a terra e triangoli (+0.5 ATT, +1.5 Ordine, -0.05 cons/az)": (
        {"att": 0.5, "dif": 0.0, "consumo": -0.05, "ordine": 1.5},
        {"Nome Carta": "Triangoli Stretti", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+6 ATT e controllo per 1 azione", "Costo Stam": 0.3},
    ),
    "Verticale sulle fasce (+1.0 ATT, +0.06 cons/az)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.06, "ordine": 0.0},
        {"Nome Carta": "Taglio Esterno", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+6.5 ATT sulle fasce per 1 azione", "Costo Stam": 0.4},
    ),
    "Giro palla 'Fai correre loro' (+1.0 DIF, +2.0 Ordine, -0.08 cons/az)": (
        {"att": 0.0, "dif": 1.0, "consumo": -0.08, "ordine": 2.0},
        {"Nome Carta": "Rondo Gestione", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+5 DIF per spezzare il ritmo per 1 azione", "Costo Stam": 0.2},
    ),
    "Palla lunga 'Arrangiati davanti' (+1.5 ATT, -1.5 Ordine, +0.05 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.05, "ordine": -1.5},
        {"Nome Carta": "Lancione Pivot", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+7 ATT diretto per 1 azione", "Costo Stam": 0.4},
    ),
    "Scambi rapidi a uno-due (+1.5 ATT, +1.0 Ordine, +0.05 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.05, "ordine": 1.0},
        {"Nome Carta": "Uno-Due Rapido", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+6.5 ATT nello stretto per 1 azione", "Costo Stam": 0.35},
    ),
    "Sponda sul pivot e appoggio (+0.5 ATT, +1.0 DIF, +1.5 Ordine, -0.04 cons/az)": (
        {"att": 0.5, "dif": 1.0, "consumo": -0.04, "ordine": 1.5},
        {"Nome Carta": "Sponda e Scarico", "Famiglia": "Idea di gioco", "Momento": "A scelta", "Effetto": "+6 ATT o DIF su appoggio per 1 azione", "Costo Stam": 0.3},
    ),
}

TATTICHE = {
    "Contropiede fulmineo (+1.5 ATT, +0.08 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.08, "ordine": 0.0},
        {"Nome Carta": "Ripartenza Letale", "Famiglia": "Tattica", "Momento": "Dopo recupero", "Effetto": "+8 ATT dopo recupero per 1 azione", "Costo Stam": 0.5},
    ),
    "Pressing a ondate (+1.5 DIF, +0.12 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": 0.12, "ordine": 0.0},
        {"Nome Carta": "Ondata Pressing", "Famiglia": "Tattica", "Momento": "Non possesso", "Effetto": "+7 DIF per forzare errore per 1 azione", "Costo Stam": 0.5},
    ),
    "Blocco basso e pulizia (+2.0 DIF, +1.5 Ordine, -0.05 cons/az)": (
        {"att": 0.0, "dif": 2.0, "consumo": -0.05, "ordine": 1.5},
        {"Nome Carta": "Muro Basso", "Famiglia": "Tattica", "Momento": "Difesa bassa", "Effetto": "+6 DIF e ordine per 1 azione", "Costo Stam": 0.2},
    ),
    "Marcatura stretta e caos (+1.5 DIF, -1.5 Ordine, +0.10 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": 0.10, "ordine": -1.5},
        {"Nome Carta": "Francobollo", "Famiglia": "Tattica", "Momento": "Su uomo chiave", "Effetto": "+6.5 DIF su uomo chiave per 1 azione", "Costo Stam": 0.4},
    ),
    "Ripartenza diretta sul portiere (+2.0 ATT, -1.0 Ordine, +0.06 cons/az)": (
        {"att": 2.0, "dif": 0.0, "consumo": 0.06, "ordine": -1.0},
        {"Nome Carta": "Lancio Veloce", "Famiglia": "Tattica", "Momento": "Ripresa dal basso", "Effetto": "+7.5 ATT in campo aperto per 1 azione", "Costo Stam": 0.35},
    ),
    "Copertura preventiva e densità (+1.5 DIF, +1.5 Ordine, -0.03 cons/az)": (
        {"att": 0.0, "dif": 1.5, "consumo": -0.03, "ordine": 1.5},
        {"Nome Carta": "Densità Centrale", "Famiglia": "Tattica", "Momento": "Fase difensiva", "Effetto": "+6 DIF e copertura transizioni per 1 azione", "Costo Stam": 0.25},
    ),
}

SPECIALITA = {
    "Palle inattive studiate (+1.0 ATT, +1.0 Ordine)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.0, "ordine": 1.0},
        {"Nome Carta": "Schema su Fermo", "Famiglia": "Specialità", "Momento": "Palla inattiva", "Effetto": "+7.5 ATT su palla inattiva per 1 azione", "Costo Stam": 0.2},
    ),
    "Cambio marcia nel finale (+1.0 ATT, +0.05 cons/az)": (
        {"att": 1.0, "dif": 0.0, "consumo": 0.05, "ordine": 0.0},
        {"Nome Carta": "Sprint Finale", "Famiglia": "Specialità", "Momento": "Ultimo quarto", "Effetto": "+8 ATT nell'ultimo quarto per 1 azione", "Costo Stam": 0.5},
    ),
    "Calma sotto pressione (+1.0 DIF, +2.5 Ordine)": (
        {"att": 0.0, "dif": 1.0, "consumo": 0.0, "ordine": 2.5},
        {"Nome Carta": "Testa Fredda", "Famiglia": "Specialità", "Momento": "Momento caldo", "Effetto": "+6 DIF nei momenti caldi per 1 azione", "Costo Stam": 0.2},
    ),
    "Rotazione lampo (+2.5 Ordine, -0.04 cons/az)": (
        {"att": 0.0, "dif": 0.0, "consumo": -0.04, "ordine": 2.5},
        {"Nome Carta": "Cambio Lampo", "Famiglia": "Specialità", "Momento": "Dopo cambio", "Effetto": "+5.5 DIF/ritmo dopo cambio per 1 azione", "Costo Stam": 0.2},
    ),
    "Pressione sulle rimesse (+1.5 ATT, +0.06 cons/az)": (
        {"att": 1.5, "dif": 0.0, "consumo": 0.06, "ordine": 0.0},
        {"Nome Carta": "Morso su Rimessa", "Famiglia": "Specialità", "Momento": "Rimessa laterale", "Effetto": "+7 ATT su recupero alto per 1 azione", "Costo Stam": 0.35},
    ),
    "Gestione del vantaggio (+1.0 DIF, +2.0 Ordine, -0.05 cons/az)": (
        {"att": 0.0, "dif": 1.0, "consumo": -0.05, "ordine": 2.0},
        {"Nome Carta": "Controllo Gara", "Famiglia": "Specialità", "Momento": "In vantaggio", "Effetto": "+6 DIF per gestire il vantaggio per 1 azione", "Costo Stam": 0.2},
    ),
}

if "step" not in st.session_state:
    st.session_state.step = 1
if "data_1a" not in st.session_state:
    st.session_state.data_1a = {
        "nome": "Massimiliano",
        "cognome": "Chirico",
        "soprannome": "",
        "mod_label": list(MODULI.keys())[0],
        "idea_label": list(IDEE.keys())[0],
    }
if "data_1b" not in st.session_state:
    st.session_state.data_1b = {
        "tatt_label": list(TATTICHE.keys())[0],
        "spec_label": list(SPECIALITA.keys())[0],
        "ruolo_run": "Giocatore-allenatore (doppio ruolo, -1.5 Ordine, scheda #1 in rosa)",
        "ruolo_campo": "DIF",
    }
if "data_1c" not in st.session_state:
    st.session_state.data_1c = {
        "nome_squadra": "Polemica Team",
        "seed_pool": 2026,
        "scelti_ids": [],
        "auto_fill": False,
        "vice_id": None,
        "pres_id": None,
        "resp_id": None,
    }


def vai_a_step(n):
    st.session_state.step = n
    st.rerun()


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


def calcola_stato_1a(mod_label, idea_label):
    schieramento, bm, cm = MODULI[mod_label]
    bi, ci = IDEE[idea_label]
    stats = {k: round(bm[k] + bi[k], 2) for k in ["att", "dif", "consumo", "ordine"]}
    carte = [cm, ci]
    return schieramento, stats, carte


def calcola_stato_1ab(mod_label, idea_label, tatt_label, spec_label, ruolo_run, ruolo_campo, nome, cognome, soprannome):
    schieramento, stats, carte = calcola_stato_1a(mod_label, idea_label)
    bt, ct = TATTICHE[tatt_label]
    bs, cs = SPECIALITA[spec_label]

    for k in ["att", "dif", "consumo", "ordine"]:
        stats[k] = round(stats[k] + bt[k] + bs[k], 2)
    carte.extend([ct, cs])

    is_gioc_all = ruolo_run.startswith("Giocatore-allenatore")
    if not is_gioc_all:
        stats["ordine"] = round(stats["ordine"] + 3.0, 2)
        carte.append({"Nome Carta": "Guida Bordo Campo", "Famiglia": "Specialità", "Momento": "Lettura gara", "Effetto": "+5 ATT o DIF leggendo il match", "Costo Stam": 0.1})
        carte.append({"Nome Carta": "Lettura Allenatore", "Famiglia": "Specialità", "Momento": "1x match", "Effetto": "Carta extra: +6.5 ATT o DIF in 1 azione", "Costo Stam": 0.1})
    else:
        stats["ordine"] = round(stats["ordine"] - 1.5, 2)
        carte.append({"Nome Carta": "Voce in Campo", "Famiglia": "Specialità", "Momento": "In campo", "Effetto": "+6 ATT trascinando i compagni per 1 azione", "Costo Stam": 0.4})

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
        nome_puro = f"{nome} {cognome}".strip()
        etichetta_ag = f"{nome} '{soprannome}' {cognome}".strip() if soprannome else nome_puro
        scheda_ag = {
            "ID": 0,
            "Ruolo": ruolo_campo,
            "Nome": f"{etichetta_ag} [ALL-GIOC]",
            "ATT": att_ag,
            "DIF": dif_ag,
            "OVR": calcola_overall(ruolo_campo, att_ag, dif_ag),
            "Stamina": stam_ag,
            "Tratto": "Strappo in fascia",
            "Attitudine Staff": "Allenatore",
            "Skill Staff": 85,
        }

    return schieramento, is_gioc_all, stats, carte, scheda_ag


def mostra_stato_e_carte(titolo_box, stats, carte):
    st.markdown("---")
    st.markdown(f"#### {titolo_box}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ATT (peso offensivo)", f"{stats['att']:+.1f}")
    m2.metric("DIF (tenuta difensiva)", f"{stats['dif']:+.1f}")
    m3.metric("Consumo / azione", f"{stats['consumo']:+.2f}")
    m4.metric("Ordine (lucidità e cambi)", f"{stats['ordine']:+.1f}")

    st.markdown(f"**Mazzo generato finora ({len(carte)} carte):**")
    for idx, c in enumerate(carte, start=1):
        st.markdown(
            f'<div class="card-item"><strong>{idx}. {c["Nome Carta"]}</strong> '
            f'<span style="color:#475569;">({c["Famiglia"]} · {c["Momento"]})</span><br>'
            f'<span>{c["Effetto"]}</span> · '
            f'<span style="color:#64748b;">Costo stamina: {c["Costo Stam"]:.2f}</span></div>',
            unsafe_allow_html=True,
        )


st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">⚽ Polemica League Manager</div>
        <p class="hero-sub">Percorso guidato passo dopo passo: ogni scelta aggiorna lo stato della squadra e costruisce il tuo mazzo.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

step_labels = {
    1: "Step 1 di 4 · Fase 1A (Identità, Modulo e Idea)",
    2: "Step 2 di 4 · Fase 1B (Tattica, Specialità e Ruolo)",
    3: "Step 3 di 4 · Fase 1C (Squadra, Rosa da 20 e Staff)",
    4: "Step 4 di 4 · Riepilogo Run",
}
st.progress(st.session_state.step / 4, text=step_labels[st.session_state.step])

# =====================================================================
# STEP 1: FASE 1A
# =====================================================================
if st.session_state.step == 1:
    st.markdown('<span class="step-badge">FASE 1A</span>', unsafe_allow_html=True)
    st.subheader("Identità, Modulo e Idea di Gioco")

    st.markdown(
        """
        <div class="legend-box">
            <strong>Guida ai parametri della squadra:</strong><br>
            • <strong>ATT:</strong> spinta offensiva e pericolosità quando la squadra attacca.<br>
            • <strong>DIF:</strong> solidità difensiva e capacità di reggere la pressione avversaria.<br>
            • <strong>Consumo / azione:</strong> quanta stamina extra consumano i giocatori ad azione (valori positivi stancano di più, valori negativi fanno risparmiare fiato).<br>
            • <strong>Ordine:</strong> tenuta mentale, precisione nei cambi e resistenza al caos nei momenti caldi.
        </div>
        """,
        unsafe_allow_html=True,
    )

    d1a = st.session_state.data_1a
    c1, c2, c3 = st.columns(3)
    with c1:
        nome = st.text_input("Nome", value=d1a["nome"])
    with c2:
        cognome = st.text_input("Cognome", value=d1a["cognome"])
    with c3:
        soprannome = st.text_input("Soprannome (opzionale)", value=d1a["soprannome"])

    mod_label = st.selectbox(
        "1. Modulo di riferimento",
        list(MODULI.keys()),
        index=list(MODULI.keys()).index(d1a["mod_label"]),
    )
    idea_label = st.selectbox(
        "2. Idea di gioco",
        list(IDEE.keys()),
        index=list(IDEE.keys()).index(d1a["idea_label"]),
    )

    _, stats_1a, carte_1a = calcola_stato_1a(mod_label, idea_label)
    mostra_stato_e_carte("Stato attuale e carte generate (Fase 1A)", stats_1a, carte_1a)

    st.markdown("")
    if st.button("Prosegui alla Fase 1B →", type="primary"):
        st.session_state.data_1a = {
            "nome": nome.strip() or "Massimiliano",
            "cognome": cognome.strip() or "Chirico",
            "soprannome": soprannome.strip(),
            "mod_label": mod_label,
            "idea_label": idea_label,
        }
        vai_a_step(2)

# =====================================================================
# STEP 2: FASE 1B
# =====================================================================
elif st.session_state.step == 2:
    st.markdown('<span class="step-badge">FASE 1B</span>', unsafe_allow_html=True)
    st.subheader("Tattica, Specialità e Ruolo nella Run")

    d1a = st.session_state.data_1a
    d1b = st.session_state.data_1b

    tatt_label = st.selectbox(
        "3. Tattica",
        list(TATTICHE.keys()),
        index=list(TATTICHE.keys()).index(d1b["tatt_label"]),
    )
    spec_label = st.selectbox(
        "4. Specialità",
        list(SPECIALITA.keys()),
        index=list(SPECIALITA.keys()).index(d1b["spec_label"]),
    )

    ruolo_options = [
        "Giocatore-allenatore (doppio ruolo, -1.5 Ordine, scheda #1 in rosa)",
        "Solo allenatore (+3.0 Ordine, +1 carta extra)",
    ]
    ruolo_run = st.radio(
        "5. Come imposti il tuo ruolo nella run?",
        ruolo_options,
        index=ruolo_options.index(d1b["ruolo_run"]),
    )

    is_gioc_all = ruolo_run.startswith("Giocatore-allenatore")
    ruolo_campo = d1b["ruolo_campo"]
    if is_gioc_all:
        ruoli_campo = ["ATT", "CC", "DIF", "POR"]
        ruolo_campo = st.selectbox(
            "Scegli il tuo ruolo in campo (#1 in rosa)",
            ruoli_campo,
            index=ruoli_campo.index(ruolo_campo),
        )

    _, _, stats_1ab, carte_1ab, scheda_ag = calcola_stato_1ab(
        d1a["mod_label"],
        d1a["idea_label"],
        tatt_label,
        spec_label,
        ruolo_run,
        ruolo_campo,
        d1a["nome"],
        d1a["cognome"],
        d1a["soprannome"],
    )
    mostra_stato_e_carte("Stato aggiornato e mazzo generato (Fase 1A + 1B)", stats_1ab, carte_1ab)

    if scheda_ag:
        st.markdown(
            f"**Scheda stimata #1 in rosa:** {scheda_ag['Nome']} · **{scheda_ag['Ruolo']}** · "
            f"ATT {scheda_ag['ATT']} / DIF {scheda_ag['DIF']} / OVR {scheda_ag['OVR']} · Stamina {scheda_ag['Stamina']}"
        )

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Torna a 1A"):
            vai_a_step(1)
    with col_next:
        if st.button("Prosegui alla Fase 1C →", type="primary"):
            st.session_state.data_1b = {
                "tatt_label": tatt_label,
                "spec_label": spec_label,
                "ruolo_run": ruolo_run,
                "ruolo_campo": ruolo_campo,
            }
            vai_a_step(3)

# =====================================================================
# STEP 3: FASE 1C
# =====================================================================
elif st.session_state.step == 3:
    st.markdown('<span class="step-badge">FASE 1C</span>', unsafe_allow_html=True)
    st.subheader("Nome Squadra, Rosa (20) e Staff")

    d1a = st.session_state.data_1a
    d1b = st.session_state.data_1b
    d1c = st.session_state.data_1c

    _, is_gioc_all, _, _, _ = calcola_stato_1ab(
        d1a["mod_label"], d1a["idea_label"], d1b["tatt_label"], d1b["spec_label"],
        d1b["ruolo_run"], d1b["ruolo_campo"], d1a["nome"], d1a["cognome"], d1a["soprannome"]
    )

    c_sq, c_btn = st.columns([3, 1])
    with c_sq:
        nome_squadra = st.text_input("Nome della squadra", value=d1c["nome_squadra"])
    with c_btn:
        st.markdown("<div style='height: 1.75rem;'></div>", unsafe_allow_html=True)
        if st.button("🎲 Cambia pool (40 giocatori)"):
            st.session_state.data_1c["seed_pool"] = int(d1c["seed_pool"]) + 1
            st.session_state.data_1c["scelti_ids"] = []
            st.rerun()

    nome_puro = f"{d1a['nome']} {d1a['cognome']}".strip()
    pool_40 = genera_pool_40(
        escludi_nome=nome_puro if is_gioc_all else "",
        seed=int(st.session_state.data_1c["seed_pool"]),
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

    with st.expander("Pool completo (40 giocatori ordinati per ruolo)", expanded=True):
        st.dataframe(df_pool, use_container_width=True, hide_index=True)

    opzioni_pool = {
        f"#{g['ID']:02d} [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} (ATT {g['ATT']}/DIF {g['DIF']}, Stam {g['Stamina']})": g["ID"]
        for g in pool_40
    }
    label_by_id = {v: k for k, v in opzioni_pool.items()}
    default_labels = [label_by_id[gid] for gid in d1c["scelti_ids"] if gid in label_by_id][:posti_da_scegliere]

    auto_fill = st.checkbox(
        "Completa automaticamente i posti mancanti con i migliori per Overall",
        value=d1c["auto_fill"],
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
    st.markdown("#### Composizione Staff (scelto esclusivamente tra i restanti del pool)")
    restanti_staff = [g for g in pool_40 if g["ID"] not in scelti_ids]
    restanti_ordinati = sorted(restanti_staff, key=lambda x: x["Skill Staff"], reverse=True)

    if len(restanti_ordinati) >= 3:
        opzioni_staff = {
            f"#{g['ID']:02d} {g['Nome']} — Attitudine: {g['Attitudine Staff']} (Skill {g['Skill Staff']})": g["ID"]
            for g in restanti_ordinati
        }
        staff_labels = list(opzioni_staff.keys())

        idx_v = next((i for i, l in enumerate(staff_labels) if opzioni_staff[l] == d1c["vice_id"]), 0)
        c_v, c_p, c_r = st.columns(3)
        with c_v:
            vice_lbl = st.selectbox("Vice-allenatore", staff_labels, index=idx_v)
        pres_opts = [l for l in staff_labels if l != vice_lbl]
        idx_p = next((i for i, l in enumerate(pres_opts) if opzioni_staff[l] == d1c["pres_id"]), 0)
        with c_p:
            pres_lbl = st.selectbox("Presidente", pres_opts, index=idx_p)
        resp_opts = [l for l in pres_opts if l != pres_lbl]
        idx_r = next((i for i, l in enumerate(resp_opts) if opzioni_staff[l] == d1c["resp_id"]), 0)
        with c_r:
            resp_lbl = st.selectbox("Responsabile", resp_opts, index=idx_r)

        vice_id = opzioni_staff[vice_lbl]
        pres_id = opzioni_staff[pres_lbl]
        resp_id = opzioni_staff[resp_lbl]
    else:
        st.warning("Seleziona meno giocatori per la rosa così restano almeno 3 giocatori fuori per lo staff.")
        vice_id = pres_id = resp_id = None

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Torna a 1B"):
            vai_a_step(2)
    with col_next:
        if st.button("Completa e vai al Riepilogo →", type="primary"):
            st.session_state.data_1c = {
                "nome_squadra": nome_squadra.strip() or "Polemica Team",
                "seed_pool": int(st.session_state.data_1c["seed_pool"]),
                "scelti_ids": scelti_ids,
                "auto_fill": auto_fill,
                "vice_id": vice_id,
                "pres_id": pres_id,
                "resp_id": resp_id,
            }
            vai_a_step(4)

# =====================================================================
# STEP 4: RIEPILOGO
# =====================================================================
else:
    st.markdown('<span class="step-badge">RIEPILOGO RUN</span>', unsafe_allow_html=True)
    d1a = st.session_state.data_1a
    d1b = st.session_state.data_1b
    d1c = st.session_state.data_1c

    schieramento, is_gioc_all, stats, carte, scheda_ag = calcola_stato_1ab(
        d1a["mod_label"], d1a["idea_label"], d1b["tatt_label"], d1b["spec_label"],
        d1b["ruolo_run"], d1b["ruolo_campo"], d1a["nome"], d1a["cognome"], d1a["soprannome"]
    )

    nome_completo = f"{d1a['nome']} {d1a['cognome']}".strip()
    if d1a["soprannome"]:
        nome_completo += f" ('{d1a['soprannome']}')"

    st.subheader(f"{d1c['nome_squadra']} — Riepilogo Setup")
    st.markdown(
        f"**Allenatore:** {nome_completo} · **Modulo:** `{schieramento}` · "
        f"**Modalità:** {'Giocatore-allenatore' if is_gioc_all else 'Solo allenatore'}"
    )

    mostra_stato_e_carte("Stato finale e mazzo completo generato", stats, carte)

    nome_puro = f"{d1a['nome']} {d1a['cognome']}".strip()
    pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(d1c["seed_pool"]))
    by_id = {g["ID"]: g for g in pool_40}

    vice_g = by_id.get(d1c["vice_id"])
    pres_g = by_id.get(d1c["pres_id"])
    resp_g = by_id.get(d1c["resp_id"])

    st.markdown("#### Staff assegnato (fuori dalla rosa dei 20)")
    sc1, sc2, sc3 = st.columns(3)
    sc1.write(f"**Vice-allenatore:** {vice_g['Nome']} (Skill {vice_g['Skill Staff']})" if vice_g else "**Vice-allenatore:** —")
    sc2.write(f"**Presidente:** {pres_g['Nome']} (Skill {pres_g['Skill Staff']})" if pres_g else "**Presidente:** —")
    sc3.write(f"**Responsabile:** {resp_g['Nome']} (Skill {resp_g['Skill Staff']})" if resp_g else "**Responsabile:** —")

    rosa_finale = []
    if scheda_ag:
        rosa_finale.append(scheda_ag)
    for gid in d1c["scelti_ids"]:
        if gid in by_id:
            rosa_finale.append(by_id[gid])
    rosa_finale.sort(key=lambda g: (0 if g["ID"] == 0 else 1, ORDINE_RUOLI[g["Ruolo"]], -g["OVR"]))

    st.markdown(f"#### Rosa selezionata ({len(rosa_finale)} / 20)")
    if rosa_finale:
        df_rosa = pd.DataFrame(rosa_finale)[["ID", "Ruolo", "Nome", "ATT", "DIF", "OVR", "Stamina", "Tratto"]]
        st.dataframe(df_rosa, use_container_width=True, hide_index=True)
    else:
        st.info("Nessun giocatore ancora confermato nella rosa. Torna allo Step 3 per selezionarli o attivare il completamento automatico.")

    st.markdown("")
    c_b1, c_b2 = st.columns([1, 3])
    with c_b1:
        if st.button("← Modifica Step 3"):
            vai_a_step(3)
    with c_b2:
        if st.button("Ricomincia nuova run"):
            st.session_state.step = 1
            st.session_state.data_1c["scelti_ids"] = []
            st.rerun()
