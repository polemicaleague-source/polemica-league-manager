import random
import pandas as pd
import streamlit as st
from dati_regole import NOMI_POLEMICA_75, calcola_stato_completo, genera_pool_40
from step_torneo import ottieni_rivali_configurati


def _rose_rivali_simulate(rivali, seed=2026):
    rng = random.Random(seed + 900)
    nomi_pool = list(dict.fromkeys(NOMI_POLEMICA_75))
    rng.shuffle(nomi_pool)
    idx_nome = 0
    rose_riv = {}
    for r in rivali:
        sq = r["Squadra"]
        giocatori_sq = []
        for ruolo in ["POR", "DIF", "DIF", "CC", "CC", "ATT", "ATT"]:
            nome_g = nomi_pool[idx_nome % len(nomi_pool)]
            idx_nome += 1
            giocatori_sq.append({"Nome": nome_g, "Ruolo": ruolo})
        rose_riv[sq] = giocatori_sq
    return rose_riv


def _calendario_girone(squadre, seed=2026):
    rng = random.Random(seed + 301)
    lista = list(squadre)
    rng.shuffle(lista)
    if len(lista) % 2 == 1:
        lista.append("RIPOSO")

    n = len(lista)
    half = n // 2
    giornate = []
    rot = lista[:]

    for _ in range(n - 1):
        match_day = []
        for i in range(half):
            casa = rot[i]
            trasferta = rot[n - 1 - i]
            if casa != "RIPOSO" and trasferta != "RIPOSO":
                match_day.append({"casa": casa, "trasferta": trasferta, "gol_casa": None, "gol_trasferta": None, "giocata": False})
        giornate.append(match_day)
        rot = [rot[0]] + [rot[-1]] + rot[1:-1]

    return giornate


def _turni_coppa(squadre, seed=2026):
    rng = random.Random(seed + 707)
    partecipanti = list(squadre)
    rng.shuffle(partecipanti)

    turni = []
    if len(partecipanti) > 8:
        n_prelim = (len(partecipanti) - 8) * 2
        prelim_sq = partecipanti[:n_prelim]
        bye_sq = partecipanti[n_prelim:]
        prelim_match = [
            {"casa": prelim_sq[i], "trasferta": prelim_sq[i + 1], "gol_casa": None, "gol_trasferta": None, "giocata": False}
            for i in range(0, len(prelim_sq), 2)
        ]
        turni.append({"nome_turno": "Turno Preliminare", "bye": bye_sq, "partite": prelim_match})
    else:
        turni.append({
            "nome_turno": "Quarti di Finale",
            "bye": [],
            "partite": [
                {"casa": partecipanti[i], "trasferta": partecipanti[i + 1], "gol_casa": None, "gol_trasferta": None, "giocata": False}
                for i in range(0, len(partecipanti), 2)
            ],
        })
    return turni


def inizializza_stato_torneo_live():
    d_sr = st.session_state.data_squadra_rosa
    d_tor = st.session_state.data_torneo
    sq_utente = d_sr["nome_squadra"].strip() or "Polemica Team"
    rivali = ottieni_rivali_configurati(d_tor, sq_utente)
    tutte_squadre = [sq_utente] + [r["Squadra"] for r in rivali]
    forza_map = {sq_utente: 78}
    for r in rivali:
        forza_map[r["Squadra"]] = r["Forza Rosa"]

    chiave_cfg = (
        d_tor["nome_torneo"],
        d_tor["formula"],
        int(d_tor["n_squadre"]),
        sq_utente,
        tuple(tutte_squadre),
        int(d_tor.get("seed_rivali", 2026)),
    )

    if st.session_state.get("torneo_live_key") == chiave_cfg:
        return st.session_state.torneo_live

    if d_tor["formula"] == "Coppa a eliminazione diretta":
        struttura = {"tipo": "coppa", "turni": _turni_coppa(tutte_squadre, chiave_cfg[5])}
    else:
        struttura = {
            "tipo": "campionato",
            "con_playoff": d_tor["formula"] == "Campionato + Playoff finali",
            "giornate": _calendario_girone(tutte_squadre, chiave_cfg[5]),
            "playoff_turni": [],
        }

    stato = {
        "formula": d_tor["formula"],
        "nome_torneo": d_tor["nome_torneo"],
        "squadre": tutte_squadre,
        "sq_utente": sq_utente,
        "forza_map": forza_map,
        "struttura": struttura,
        "giornata_corrente": 1,
        "marcatori": {},
        "assist": {},
        "rose_rivali": _rose_rivali_simulate(rivali, chiave_cfg[5]),
    }
    st.session_state.torneo_live_key = chiave_cfg
    st.session_state.torneo_live = stato
    return stato


def _giocatori_squadra_per_stats(sq, stato):
    if sq == stato["sq_utente"]:
        d_is = st.session_state.data_identita_stile
        d_tr = st.session_state.data_tattica_ruolo
        d_sr = st.session_state.data_squadra_rosa
        _, is_gioc_all, _, _, scheda_ag = calcola_stato_completo(d_is, d_tr)
        nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
        pool_40 = genera_pool_40(escludi_nome=nome_puro if is_gioc_all else "", seed=int(d_sr["seed_pool"]))
        by_id = {g["ID"]: g for g in pool_40}
        rosa = []
        if scheda_ag:
            rosa.append({"ID": scheda_ag["ID"], "Nome": scheda_ag["Nome"], "Ruolo": scheda_ag["Ruolo"]})
        for gid in d_sr["scelti_ids"]:
            if gid in by_id:
                rosa.append({"ID": by_id[gid]["ID"], "Nome": by_id[gid]["Nome"], "Ruolo": by_id[gid]["Ruolo"]})

        conv_ids = st.session_state.get("convocati_ids", [])
        if conv_ids:
            filtrati = [g for g in rosa if g["ID"] in conv_ids]
            if filtrati:
                return filtrati
        if rosa:
            return rosa
    return stato["rose_rivali"].get(sq, [{"Nome": f"Giocatore {sq}", "Ruolo": "ATT"}])


def _registra_gol_e_assist(sq, gol, stato, rng):
    if gol <= 0:
        return
    rosa = _giocatori_squadra_per_stats(sq, stato)
    pesi_gol = [4.0 if g["Ruolo"] == "ATT" else (2.5 if g["Ruolo"] == "CC" else (1.0 if g["Ruolo"] == "DIF" else 0.1)) for g in rosa]
    pesi_ast = [3.5 if g["Ruolo"] == "CC" else (2.5 if g["Ruolo"] == "ATT" else (2.0 if g["Ruolo"] == "DIF" else 0.1)) for g in rosa]

    for _ in range(gol):
        marcatore = rng.choices(rosa, weights=pesi_gol, k=1)[0]["Nome"]
        chiave_m = (marcatore, sq)
        stato["marcatori"][chiave_m] = stato["marcatori"].get(chiave_m, 0) + 1

        if rng.random() < 0.75:
            candidati_ast = [g["Nome"] for g in rosa if g["Nome"] != marcatore] or [marcatore]
            pesi_cand = [
                3.5 if g["Ruolo"] == "CC" else (2.5 if g["Ruolo"] == "ATT" else (2.0 if g["Ruolo"] == "DIF" else 0.1))
                for g in rosa if g["Nome"] in candidati_ast
            ] or [1.0]
            assistman = rng.choices(candidati_ast, weights=pesi_cand, k=1)[0]
            chiave_a = (assistman, sq)
            stato["assist"][chiave_a] = stato["assist"].get(chiave_a, 0) + 1


def _calcola_classifica(stato):
    tab = {
        sq: {"Squadra": sq, "PG": 0, "V": 0, "N": 0, "P": 0, "GF": 0, "GS": 0, "DR": 0, "Pt": 0}
        for sq in stato["squadre"]
    }
    for g in stato["struttura"]["giornate"]:
        for m in g:
            if not m["giocata"]:
                continue
            c, t = m["casa"], m["trasferta"]
            gc, gt = m["gol_casa"], m["gol_trasferta"]
            tab[c]["PG"] += 1
            tab[t]["PG"] += 1
            tab[c]["GF"] += gc
            tab[c]["GS"] += gt
            tab[t]["GF"] += gt
            tab[t]["GS"] += gc
            if gc > gt:
                tab[c]["V"] += 1
                tab[c]["Pt"] += 3
                tab[t]["P"] += 1
            elif gt > gc:
                tab[t]["V"] += 1
                tab[t]["Pt"] += 3
                tab[c]["P"] += 1
            else:
                tab[c]["N"] += 1
                tab[t]["N"] += 1
                tab[c]["Pt"] += 1
                tab[t]["Pt"] += 1

    for row in tab.values():
        row["DR"] = row["GF"] - row["GS"]

    ordinata = sorted(tab.values(), key=lambda x: (-x["Pt"], -x["DR"], -x["GF"], x["Squadra"]))
    for pos, row in enumerate(ordinata, start=1):
        row["Pos"] = pos
    return ordinata


def _forza_effettiva_squadra(sq, stato):
    base = stato["forza_map"].get(sq, 76)
    if sq == stato["sq_utente"]:
        bm = st.session_state.get("bonus_malus_pre_partita", {})
        delta_forza = (bm.get("att", 0.0) + bm.get("dif", 0.0) + bm.get("ordine", 0.0)) * 0.8
        return max(55.0, min(95.0, base + delta_forza))
    return float(base)


def _simula_partita(m, stato, rng, consenti_pareggio=True):
    fc = _forza_effettiva_squadra(m["casa"], stato)
    ft = _forza_effettiva_squadra(m["trasferta"], stato)
    diff = (fc - ft) / 12.0

    gc = max(0, int(round(rng.gauss(1.5 + diff, 1.1))))
    gt = max(0, int(round(rng.gauss(1.3 - diff, 1.1))))

    if not consenti_pareggio and gc == gt:
        if rng.random() < 0.5 + max(-0.35, min(0.35, diff * 0.2)):
            gc += 1
        else:
            gt += 1

    m["gol_casa"] = gc
    m["gol_trasferta"] = gt
    m["giocata"] = True
    _registra_gol_e_assist(m["casa"], gc, stato, rng)
    _registra_gol_e_assist(m["trasferta"], gt, stato, rng)


def _avanza_coppa_se_necessario(stato, rng):
    turni = stato["struttura"]["turni"]
    ultimo = turni[-1]
    if not all(m["giocata"] for m in ultimo["partite"]):
        return

    qualificati = list(ultimo.get("bye", []))
    for m in ultimo["partite"]:
        vincitore = m["casa"] if m["gol_casa"] > m["gol_trasferta"] else m["trasferta"]
        qualificati.append(vincitore)

    if len(qualificati) <= 1:
        return

    nome_map = {8: "Quarti di Finale", 4: "Semifinali", 2: "Finale"}
    nome_turno = nome_map.get(len(qualificati), f"Turno a {len(qualificati)}")
    nuove_partite = [
        {"casa": qualificati[i], "trasferta": qualificati[i + 1], "gol_casa": None, "gol_trasferta": None, "giocata": False}
        for i in range(0, len(qualificati), 2)
    ]
    turni.append({"nome_turno": nome_turno, "bye": [], "partite": nuove_partite})


def _avanza_campionato_e_playoff(stato, rng):
    struttura = stato["struttura"]
    giornate = struttura["giornate"]
    tutte_giocate = all(m["giocata"] for g in giornate for m in g)

    if tutte_giocate and struttura.get("con_playoff") and not struttura.get("playoff_turni"):
        classifica = _calcola_classifica(stato)
        n_sq = len(stato["squadre"])
        n_po = 4 if n_sq <= 7 else 8
        qualificate = [r["Squadra"] for r in classifica[:n_po]]
        nome_map = {8: "Playoff · Quarti di Finale", 4: "Playoff · Semifinali", 2: "Playoff · Finale"}
        partite_po = [
            {"casa": qualificati[i], "trasferta": qualificati[len(qualificati) - 1 - i], "gol_casa": None, "gol_trasferta": None, "giocata": False}
            for i in range(len(qualificati) // 2)
        ]
        struttura["playoff_turni"].append({"nome_turno": nome_map.get(len(qualificati), "Playoff"), "partite": partite_po})
    elif struttura.get("playoff_turni"):
        ultimo_po = struttura["playoff_turni"][-1]
        if all(m["giocata"] for m in ultimo_po["partite"]):
            vincitori = [
                m["casa"] if m["gol_casa"] > m["gol_trasferta"] else m["trasferta"]
                for m in ultimo_po["partite"]
            ]
            if len(vincitori) > 1:
                nome_map = {4: "Playoff · Semifinali", 2: "Playoff · Finale"}
                prossime = [
                    {"casa": vincitori[i], "trasferta": vincitori[i + 1], "gol_casa": None, "gol_trasferta": None, "giocata": False}
                    for i in range(0, len(vincitori), 2)
                ]
                struttura["playoff_turni"].append({"nome_turno": nome_map.get(len(vincitori), "Playoff"), "partite": prossime})


def _turno_attivo_e_partite(stato):
    g_idx = stato["giornata_corrente"] - 1
    struttura = stato["struttura"]

    if struttura["tipo"] == "coppa":
        for t in struttura["turni"]:
            if not all(m["giocata"] for m in t["partite"]):
                return t["nome_turno"], t["partite"], False
        return "Torneo concluso", [], False

    giornate = struttura["giornate"]
    if g_idx < len(giornate):
        return f"Giornata {stato['giornata_corrente']} (Girone)", giornate[g_idx], True

    if struttura.get("con_playoff"):
        for t in struttura.get("playoff_turni", []):
            if not all(m["giocata"] for m in t["partite"]):
                return t["nome_turno"], t["partite"], False

    return "Torneo concluso", [], False


def _controlla_avanzamento_turno(stato):
    rng = random.Random(202600 + stato["giornata_corrente"] * 17)
    struttura = stato["struttura"]
    if struttura["tipo"] == "coppa":
        turni = struttura["turni"]
        turno_attivo = next((t for t in turni if not all(m["giocata"] for m in t["partite"])), None)
        if turno_attivo and all(m["giocata"] for m in turno_attivo["partite"]):
            _avanza_coppa_se_necessario(stato, rng)
            stato["giornata_corrente"] += 1
    else:
        g_idx = stato["giornata_corrente"] - 1
        giornate = struttura["giornate"]
        if g_idx < len(giornate) and all(m["giocata"] for m in giornate[g_idx]):
            _avanza_campionato_e_playoff(stato, rng)
            stato["giornata_corrente"] += 1
        elif struttura.get("con_playoff"):
            po_turni = struttura.get("playoff_turni", [])
            turno_po = next((t for t in po_turni if not all(m["giocata"] for m in t["partite"])), None)
            if turno_po and all(m["giocata"] for m in turno_po["partite"]):
                _avanza_campionato_e_playoff(stato, rng)
                stato["giornata_corrente"] += 1


def simula_altre_partite_turno(stato):
    _, partite_turno, consenti_pareggio = _turno_attivo_e_partite(stato)
    rng = random.Random(202600 + stato["giornata_corrente"] * 31)
    for m in partite_turno:
        if not m["giocata"] and stato["sq_utente"] not in (m["casa"], m["trasferta"]):
            _simula_partita(m, stato, rng, consenti_pareggio=consenti_pareggio)
    _controlla_avanzamento_turno(stato)


def gioca_partita_utente(stato):
    _, partite_turno, consenti_pareggio = _turno_attivo_e_partite(stato)
    rng = random.Random(202600 + stato["giornata_corrente"] * 97)
    for m in partite_turno:
        if not m["giocata"] and stato["sq_utente"] in (m["casa"], m["trasferta"]):
            _simula_partita(m, stato, rng, consenti_pareggio=consenti_pareggio)
    _controlla_avanzamento_turno(stato)


def _mostra_statistiche_individuali(stato):
    st.markdown("### 📊 Statistiche Individuali")
    c_gol, c_ast = st.columns(2)

    with c_gol:
        st.markdown("**Classifica Marcatori**")
        if stato["marcatori"]:
            righe_gol = [
                {"Giocatore": nome, "Squadra": sq, "Gol": gol}
                for (nome, sq), gol in stato["marcatori"].items()
            ]
            righe_gol.sort(key=lambda x: (-x["Gol"], x["Giocatore"]))
            st.dataframe(pd.DataFrame(righe_gol), use_container_width=True, hide_index=True)
        else:
            st.caption("Nessun gol segnato finora.")

    with c_ast:
        st.markdown("**Classifica Assist**")
        if stato["assist"]:
            righe_ast = [
                {"Giocatore": nome, "Squadra": sq, "Assist": ast}
                for (nome, sq), ast in stato["assist"].items()
            ]
            righe_ast.sort(key=lambda x: (-x["Assist"], x["Giocatore"]))
            st.dataframe(pd.DataFrame(righe_ast), use_container_width=True, hide_index=True)
        else:
            st.caption("Nessun assist registrato finora.")


def _mostra_tabellone_coppa(stato):
    st.markdown("### 🏆 Tabellone Coppa a Eliminazione Diretta")
    for t in stato["struttura"]["turni"]:
        st.markdown(f"**{t['nome_turno']}**")
        righe = []
        for m in t["partite"]:
            ris = f"{m['gol_casa']} - {m['gol_trasferta']}" if m["giocata"] else "Da giocare"
            righe.append({"Casa": m["casa"], "Risultato": ris, "Trasferta": m["trasferta"]})
        if righe:
            st.dataframe(pd.DataFrame(righe), use_container_width=True, hide_index=True)
        if t.get("bye"):
            st.caption(f"Qualificate direttamente al turno successivo: {', '.join(t['bye'])}")


def render_pre_partita_torneo(vai_a_step):
    stato = inizializza_stato_torneo_live()
    giornata_num = stato["giornata_corrente"]
    dalla_seconda = giornata_num >= 2

    st.markdown('<span class="step-badge">Pre-Partita · Torneo</span>', unsafe_allow_html=True)
    st.header(f"🏆 {stato['nome_torneo']}")
    st.caption(f"Formula: {stato['formula']} · Squadre partecipanti: {len(stato['squadre'])} · Giornata {giornata_num}")

    titolo_turno, partite_turno, _ = _turno_attivo_e_partite(stato)
    match_utente = next(
        (m for m in partite_turno if not m["giocata"] and stato["sq_utente"] in (m["casa"], m["trasferta"])),
        None,
    )
    altre_da_giocare = [
        m for m in partite_turno if not m["giocata"] and stato["sq_utente"] not in (m["casa"], m["trasferta"])
    ]
    disp_confermata = st.session_state.get("disponibilita_confermata_turno") == (giornata_num, titolo_turno)

    if dalla_seconda:
        if stato["struttura"]["tipo"] == "coppa":
            _mostra_tabellone_coppa(stato)
        else:
            st.markdown("### 📋 Classifica Campionato")
            classifica = _calcola_classifica(stato)
            df_class = pd.DataFrame(classifica)[["Pos", "Squadra", "PG", "V", "N", "P", "GF", "GS", "DR", "Pt"]]
            st.dataframe(df_class, use_container_width=True, hide_index=True)

            if stato["struttura"].get("playoff_turni"):
                st.markdown("### 🥊 Tabellone Playoff")
                for t in stato["struttura"]["playoff_turni"]:
                    st.markdown(f"**{t['nome_turno']}**")
                    righe_po = [
                        {
                            "Casa": m["casa"],
                            "Risultato": f"{m['gol_casa']} - {m['gol_trasferta']}" if m["giocata"] else "Da giocare",
                            "Trasferta": m["trasferta"],
                        }
                        for m in t["partite"]
                    ]
                    st.dataframe(pd.DataFrame(righe_po), use_container_width=True, hide_index=True)

        st.markdown("---")

    st.markdown(f"### 🗓️ Partite in programma — {titolo_turno}")
    if partite_turno:
        righe_match = []
        for idx, m in enumerate(partite_turno, start=1):
            is_tua = stato["sq_utente"] in (m["casa"], m["trasferta"])
            ris = f"{m['gol_casa']} - {m['gol_trasferta']}" if m["giocata"] else ("TUA GARA" if is_tua else "Da giocare")
            righe_match.append({
                "#": idx,
                "Casa": m["casa"],
                "Esito": ris,
                "Trasferta": m["trasferta"] + (" ⭐" if is_tua else ""),
            })
        st.dataframe(pd.DataFrame(righe_match), use_container_width=True, hide_index=True)
    else:
        st.success("Tutte le partite del torneo sono state completate!")

    if dalla_seconda:
        st.markdown("---")
        _mostra_statistiche_individuali(stato)

    st.markdown("")
    if match_utente:
        n_lista14 = len(st.session_state.get("lista_14_chiavi", []))
        bm = st.session_state.get("bonus_malus_pre_partita", {})
        avversaria = match_utente["trasferta"] if match_utente["casa"] == stato["sq_utente"] else match_utente["casa"]

        if not disp_confermata:
            st.info(
                f"Prima di giocare la tua gara contro **{avversaria}**, apri la scheda pre-partita per consultare il report "
                f"sull'avversaria, gestire le disponibilità/il Presidente e comporre la lista da 14 elementi."
            )
            if st.button("📋 Vai a Recap Avversaria, Disponibilità & Lista 14 →", type="primary"):
                vai_a_step(8)
        else:
            st.success(
                f"Lista gara confermata ({n_lista14}/14 elementi) · "
                f"Impatto gara: ATT {bm.get('att', 0.0):+.1f}, DIF {bm.get('dif', 0.0):+.1f}, Ordine {bm.get('ordine', 0.0):+.1f}."
            )
            c_disp, c_altre, c_tua = st.columns([1.4, 1.3, 1.3])
            with c_disp:
                if st.button("📋 Modifica Disponibilità / Lista 14"):
                    vai_a_step(8)
            with c_altre:
                if altre_da_giocare and st.button("⏩ Simula altre partite del turno"):
                    simula_altre_partite_turno(stato)
                    st.rerun()
            with c_tua:
                if st.button("⚽ Gioca / Registra la tua partita", type="primary"):
                    gioca_partita_utente(stato)
                    st.rerun()
    elif altre_da_giocare:
        if st.button("⏩ Simula partite del turno", type="primary"):
            simula_altre_partite_turno(stato)
            st.rerun()

    st.markdown("")
    c1, c2 = st.columns([1, 3])
    with c1:
        if st.button("← Modifica Torneo"):
            vai_a_step(5)
    with c2:
        if st.button("🔄 Nuova RUN"):
            for k in [
                "torneo_live_key",
                "torneo_live",
                "convocati_ids",
                "lista_14_chiavi",
                "staff_convocato_lista14",
                "bonus_malus_pre_partita",
                "disponibilita_confermata_turno",
                "stato_disponibilita_turno",
                "malcontento_giocatori",
            ]:
                st.session_state.pop(k, None)
            st.session_state.step = 1
            st.rerun()
