import random
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Polemica League Manager — Inizio RUN",
    page_icon="⚽",
    layout="wide",
)

st.markdown(
    """
    <style>
        .main .block-container {
            max-width: 1100px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .hero-box {
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            color: #f8fafc;
            padding: 1.5rem 1.8rem;
            border-radius: 14px;
            border: 1px solid #334155;
            margin-bottom: 1.25rem;
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 700;
            margin: 0 0 0.35rem 0;
        }
        .hero-sub {
            color: #cbd5e1;
            font-size: 0.96rem;
            margin: 0;
        }
        .step-badge {
            display: inline-block;
            background: #2563eb;
            color: #ffffff;
            font-weight: 600;
            font-size: 0.8rem;
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
        }
        .legend-box {
            background-color: #f1f5f9;
            border-left: 4px solid #2563eb;
            border-radius: 8px;
            padding: 0.9rem 1.15rem;
            margin-bottom: 1.1rem;
            font-size: 0.93rem;
        }
        .card-item {
            background-color: #f8fafc;
            border: 1px solid #cbd5e1;
            border-left: 4px solid #0f766e;
            border-radius: 10px;
            padding: 0.75rem 1rem;
            margin-top: 0.45rem;
            margin-bottom: 0.95rem;
        }
        .summary-card {
            background-color: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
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


def mostra_carta_generata(carta):
    st.markdown(
        f'<div class="card-item">'
        f'<strong>Carta generata: {carta["Nome Carta"]}</strong> '
        f'<span style="color:#475569;">({carta["Famiglia"]} · Momento: {carta["Momento"]})</span><br>'
        f'<span>{carta["Effetto"]}</span> · '
        f'<span style="color:#64748b;">Costo stamina: {carta["Costo Stam"]:.2f}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def mostra_stato_in_fondo(titolo, stats, carte):
    st.markdown("---")
    st.markdown(f"#### {titolo}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ATT (spinta offensiva)", f"{stats['att']:+.1f}")
    m2.metric("DIF (tenuta difensiva)", f"{stats['dif']:+.1f}")
    m3.metric("Consumo / azione", f"{stats['consumo']:+.2f}")
    m4.metric("Ordine (lucidità e cambi)", f"{stats['ordine']:+.1f}")
    st.caption(f"Carte nel mazzo accumulate finora: {len(carte)} ({', '.join(c['Nome Carta'] for c in carte)})")


def calcola_stato_completo(d_is, d_tr):
    schieramento, bm, cm = MODULI[d_is["mod_label"]]
    bi, ci = IDEE[d_is["idea_label"]]
    bt, ct = TATTICHE[d_tr["tatt_label"]]
    bs, cs = SPECIALITA[d_tr["spec_label"]]

    stats = {
        k: round(bm[k] + bi[k] + bt[k] + bs[k], 2)
        for k in ["att", "dif", "consumo", "ordine"]
    }
    carte = [cm, ci, ct, cs]

    is_gioc_all = d_tr["ruolo_run"].startswith("Giocatore-allenatore")
    if not is_gioc_all:
        stats["ordine"] = round(stats["ordine"] + 3.0, 2)
        carte.append({"Nome Carta": "Guida Bordo Campo", "Famiglia": "Ruolo", "Momento": "Lettura gara", "Effetto": "+5 ATT o DIF leggendo il match", "Costo Stam": 0.1})
        carte.append({"Nome Carta": "Lettura Allenatore", "Famiglia": "Ruolo", "Momento": "1x match", "Effetto": "Carta extra: +6.5 ATT o DIF in 1 azione", "Costo Stam": 0.1})
    else:
        stats["ordine"] = round(stats["ordine"] - 1.5, 2)
        carte.append({"Nome Carta": "Voce in Campo", "Famiglia": "Ruolo", "Momento": "In campo", "Effetto": "+6 ATT trascinando i compagni per 1 azione", "Costo Stam": 0.4})

    scheda_ag = None
    if is_gioc_all:
        ruolo_campo = d_tr["ruolo_campo"]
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
        nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
        etichetta_ag = f"{d_is['nome']} '{d_is['soprannome']}' {d_is['cognome']}".strip() if d_is["soprannome"] else nome_puro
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


# Intestazione generale
st.markdown(
    """
    <div class="hero-box">
        <div class="hero-title">⚽ Polemica League Manager — Questionario di Inizio RUN</div>
        <p class="hero-sub">Queste domande vengono compilate una sola volta all'inizio della RUN per definire identità, stile di gioco, mazzo, rosa e staff.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

step_labels = {
    1: "Tappa 1 di 3 · Identità, Modulo e Idea di gioco",
    2: "Tappa 2 di 3 · Tattica, Specialità e Ruolo",
    3: "Tappa 3 di 3 · Squadra, Rosa e Staff",
    4: "Riepilogo completo della Squadra (Inizio RUN)",
}
st.progress(min(st.session_state.step, 4) / 4, text=step_labels[st.session_state.step])

# =====================================================================
# TAPPA 1: IDENTITÀ, MODULO E IDEA DI GIOCO
# =====================================================================
if st.session_state.step == 1:
    st.markdown('<span class="step-badge">TAPPA 1 · IDENTITÀ & STILE BASE</span>', unsafe_allow_html=True)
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

# =====================================================================
# TAPPA 2: TATTICA, SPECIALITÀ E RUOLO
# =====================================================================
elif st.session_state.step == 2:
    st.markdown('<span class="step-badge">TAPPA 2 · TATTICA, SPECIALITÀ & RUOLO</span>', unsafe_allow_html=True)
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

# =====================================================================
# TAPPA 3: SQUADRA, ROSA (20) E STAFF
# =====================================================================
elif st.session_state.step == 3:
    st.markdown('<span class="step-badge">TAPPA 3 · SQUADRA, ROSA & STAFF</span>', unsafe_allow_html=True)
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

# =====================================================================
# TAPPA 4: RIEPILOGO COMPLETO DELLA SQUADRA
# =====================================================================
else:
    st.markdown('<span class="step-badge">SQUADRA COMPLETA · INIZIO RUN</span>', unsafe_allow_html=True)
    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo
    d_sr = st.session_state.data_squadra_rosa

    schieramento, is_gioc_all, stats, carte, scheda_ag = calcola_stato_completo(d_is, d_tr)

    nome_completo = f"{d_is['nome']} {d_is['cognome']}".strip()
    if d_is["soprannome"]:
        nome_completo += f" ('{d_is['soprannome']}')"

    nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
    pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(d_sr["seed_pool"]))
    by_id = {g["ID"]: g for g in pool_40}

    vice_g = by_id.get(d_sr["vice_id"])
    pres_g = by_id.get(d_sr["pres_id"])
    resp_g = by_id.get(d_sr["resp_id"])

    st.header(f"🛡️ {d_sr['nome_squadra']}")
    st.markdown(
        f'<div class="summary-card">'
        f'<strong>Allenatore:</strong> {nome_completo} &nbsp;·&nbsp; '
        f'<strong>Modalità:</strong> {"Giocatore-allenatore" if is_gioc_all else "Solo allenatore"} &nbsp;·&nbsp; '
        f'<strong>Modulo:</strong> {schieramento}<br>'
        f'<strong>Idea di gioco:</strong> {d_is["idea_label"].split(" (")[0]} &nbsp;·&nbsp; '
        f'<strong>Tattica:</strong> {d_tr["tatt_label"].split(" (")[0]} &nbsp;·&nbsp; '
        f'<strong>Specialità:</strong> {d_tr["spec_label"].split(" (")[0]}'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("### Staff tecnico e dirigenziale")
    sc1, sc2, sc3, sc4 = st.columns(4)
    sc1.markdown(f'<div class="summary-card"><strong>Allenatore</strong><br>{nome_completo}</div>', unsafe_allow_html=True)
    sc2.markdown(
        f'<div class="summary-card"><strong>Vice-allenatore</strong><br>'
        f'{vice_g["Nome"] + f" (Skill {vice_g[\'Skill Staff\']})" if vice_g else "—"}</div>',
        unsafe_allow_html=True,
    )
    sc3.markdown(
        f'<div class="summary-card"><strong>Presidente</strong><br>'
        f'{pres_g["Nome"] + f" (Skill {pres_g[\'Skill Staff\']})" if pres_g else "—"}</div>',
        unsafe_allow_html=True,
    )
    sc4.markdown(
        f'<div class="summary-card"><strong>Responsabile</strong><br>'
        f'{resp_g["Nome"] + f" (Skill {resp_g[\'Skill Staff\']})" if resp_g else "—"}</div>',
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
    c_b1, c_b2 = st.columns([1, 3])
    with c_b1:
        if st.button("← Modifica Squadra / Rosa"):
            vai_a_step(3)
    with c_b2:
        if st.button("🔄 Avvia una nuova RUN da capo"):
            st.session_state.step = 1
            st.session_state.data_squadra_rosa["scelti_ids"] = []
            st.rerun()
