import random
import streamlit as st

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
