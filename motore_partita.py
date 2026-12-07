import random
import pandas as pd
import streamlit as st
from dati_regole import ORDINE_RUOLI, calcola_stato_completo, genera_pool_40


TRATTI_CARATTERISTICI_POOL = [
    "Leader Silenzioso",
    "Sangue Freddo",
    "Pressing Infaticabile",
    "Gamba Esplosiva",
    "Regista Lucido",
    "Rognoso / Marcatore",
    "Uomo dell'Ultimo Minuto",
    "Spogliatoio Caldo",
]

CARTE_DA_TRATTO = {
    "Leader Silenzioso": {
        "titolo": "Polso dello Spogliatoio",
        "effetto": "Riduce i cali di Ordine e protegge il morale del blocco.",
        "att": 0.2,
        "dif": 0.6,
        "ordine": 1.2,
        "consumo": -0.02,
        "morale": 2.0,
    },
    "Sangue Freddo": {
        "titolo": "Lucidità Sotto Pressione",
        "effetto": "Aumenta precisione e riduce errori e cartellini nei momenti caldi.",
        "att": 0.9,
        "dif": 0.5,
        "ordine": 0.8,
        "consumo": -0.01,
        "morale": 1.0,
    },
    "Pressing Infaticabile": {
        "titolo": "Assalto Continuo",
        "effetto": "Alza pressione e recupero palla, ma aumenta il consumo di stamina.",
        "att": 1.0,
        "dif": 0.7,
        "ordine": 0.3,
        "consumo": 0.03,
        "morale": 1.0,
    },
    "Gamba Esplosiva": {
        "titolo": "Strappo Decisivo",
        "effetto": "Potenzia strappi e pericolosità offensiva nelle transizioni.",
        "att": 1.5,
        "dif": 0.0,
        "ordine": 0.2,
        "consumo": 0.02,
        "morale": 1.5,
    },
    "Regista Lucido": {
        "titolo": "Dettaglio in Impostazione",
        "effetto": "Pulisce la manovra e migliora ordine e qualità offensiva.",
        "att": 0.8,
        "dif": 0.3,
        "ordine": 1.3,
        "consumo": -0.01,
        "morale": 1.0,
    },
    "Rognoso / Marcatore": {
        "titolo": "Muro & Ruvidezza",
        "effetto": "Chiude gli spazi difensivi, con leggero rischio fallo/cartellino.",
        "att": -0.2,
        "dif": 1.5,
        "ordine": 0.4,
        "consumo": 0.01,
        "morale": 0.5,
    },
    "Uomo dell'Ultimo Minuto": {
        "titolo": "Colpo nel Finale",
        "effetto": "Aumenta peso offensivo e spinta nei blocchi finali di gara.",
        "att": 1.4,
        "dif": 0.2,
        "ordine": 0.5,
        "consumo": 0.0,
        "morale": 2.5,
    },
    "Spogliatoio Caldo": {
        "titolo": "Scossa emotiva",
        "effetto": "Accende il morale della squadra, ma richiede ordine per non eccedere.",
        "att": 0.7,
        "dif": -0.2,
        "ordine": -0.4,
        "consumo": 0.01,
        "morale": 3.5,
    },
}


def ottieni_tratto_giocatore(giocatore):
    if giocatore.get("Tratto"):
        return giocatore["Tratto"]
    rng = random.Random(int(giocatore.get("ID", 1)) * 977 + int(round(giocatore.get("OVR", 75) * 10)))
    return rng.choice(TRATTI_CARATTERISTICI_POOL)


def _rarita_e_potenza_da_ovr(ovr):
    if ovr >= 82:
        return "Leggendaria", 5, 1.45
    if ovr >= 79:
        return "Epica", 4, 1.25
    if ovr >= 75:
        return "Rara", 3, 1.08
    return "Comune", 2, 0.95


def carta_giocatore_deterministica(giocatore):
    tratto = ottieni_tratto_giocatore(giocatore)
    base_tratto = CARTE_DA_TRATTO.get(tratto, CARTE_DA_TRATTO["Sangue Freddo"])
    rarita, potenza, moltiplicatore = _rarita_e_potenza_da_ovr(float(giocatore.get("OVR", 75)))

    return {
        "id": f"carta_gioc_{giocatore['ID']}",
        "origine": f"Giocatore · {giocatore['Nome']} ({giocatore['Ruolo']})",
        "tratto": tratto,
        "titolo": f"{base_tratto['titolo']} [{tratto}]",
        "rarita": rarita,
        "potenza": potenza,
        "descrizione": f"Tratto «{tratto}»: {base_tratto['effetto']}",
        "att": round(base_tratto["att"] * moltiplicatore, 2),
        "dif": round(base_tratto["dif"] * moltiplicatore, 2),
        "ordine": round(base_tratto["ordine"] * moltiplicatore, 2),
        "consumo": round(base_tratto["consumo"] * moltiplicatore, 3),
        "morale": round(base_tratto["morale"] * moltiplicatore, 2),
    }


def carte_questionario_iniziale():
    d_is = st.session_state.get("data_identita_stile", {})
    d_tr = st.session_state.get("data_tattica_ruolo", {})
    stile = d_tr.get("stile_gioco") or d_is.get("stile") or "Equilibrata"
    modulo = d_tr.get("modulo") or "3-2-1"

def descrivi_beneficio_carta(carta):
    parti = []
    if carta.get("att", 0.0) != 0.0:
        parti.append(f"ATT {carta['att']:+.2f}")
    if carta.get("dif", 0.0) != 0.0:
        parti.append(f"DIF {carta['dif']:+.2f}")
    if carta.get("ordine", 0.0) != 0.0:
        parti.append(f"Ordine {carta['ordine']:+.2f}")
    if carta.get("consumo", 0.0) != 0.0:
        parti.append(f"Consumo {carta['consumo']:+.3f}")
    if carta.get("morale", 0.0) != 0.0:
        parti.append(f"Morale {carta['morale']:+.2f}")
    delta_txt = " · ".join(parti) if parti else "Effetto tattico"
    return f"**{carta['titolo']}** ({carta['rarita']} · Pot. {carta['potenza']}) — {delta_txt}"
    
    return [
        {
            "id": "carta_quest_1",
            "origine": "Questionario Iniziale · Identità & Stile",
            "tratto": "Imprinting Iniziale",
            "titolo": f"Piano Gara ({stile})",
            "rarita": "Rara",
            "potenza": 3,
            "descrizione": f"Applica l'identità impostata all'inizio ({stile} · modulo {modulo}) per stabilizzare il blocco.",
            "att": 0.9 if "Offensiv" in stile or "Pressing" in stile else 0.5,
            "dif": 0.9 if "Difensiv" in stile or "Contropiede" in stile else 0.5,
            "ordine": 0.8,
            "consumo": -0.01,
            "morale": 1.5,
        },
        {
            "id": "carta_quest_2",
            "origine": "Questionario Iniziale · Tattica",
            "tratto": "Dettame Tecnico",
            "titolo": "Lettura dei Tempi",
            "rarita": "Comune",
            "potenza": 2,
            "descrizione": "Riduce gli errori di lettura e aiuta a gestire la fatica nel blocco corrente.",
            "att": 0.4,
            "dif": 0.5,
            "ordine": 0.9,
            "consumo": -0.02,
            "morale": 1.0,
        },
    ]


def assicurare_morale_overall(stato):
    if "morale_overall" not in st.session_state:
        st.session_state.morale_overall = 70.0
    return float(st.session_state.morale_overall)


def _carica_rosa_convocata(stato):
    d_is = st.session_state.data_identita_stile
    d_tr = st.session_state.data_tattica_ruolo
    d_sr = st.session_state.data_squadra_rosa

    _, is_gioc_all, _, _, scheda_ag = calcola_stato_completo(d_is, d_tr)
    nome_puro = f"{d_is['nome']} {d_is['cognome']}".strip()
    pool_40 = genera_pool_40(
        escludi_nome=nome_puro if is_gioc_all else "",
        seed=int(d_sr.get("seed_pool", 2026)),
    )
    by_id = {g["ID"]: g for g in pool_40}

    rosa = []
    if scheda_ag:
        rosa.append(dict(scheda_ag))
    for gid in d_sr.get("scelti_ids", []):
        if gid in by_id:
            rosa.append(dict(by_id[gid]))

    if not rosa:
        rosa = [dict(g) for g in pool_40[:14]]

    for g in rosa:
        g["Tratto"] = ottieni_tratto_giocatore(g)
        g["Carta"] = carta_giocatore_deterministica(g)

    rosa.sort(key=lambda g: (0 if g["ID"] == 0 else 1, ORDINE_RUOLI.get(g["Ruolo"], 9), -g["OVR"]))

    conv_ids = st.session_state.get("convocati_ids")
    if conv_ids:
        convocati = [g for g in rosa if g["ID"] in conv_ids]
        if convocati:
            return convocati[:14]
    return rosa[:14]


def _inizializza_stato_partita_blocchi(chiave_match, match_utente, avversaria, stato):
    convocati = _carica_rosa_convocata(stato)
    morale_base = assicurare_morale_overall(stato)
    bm_pre = st.session_state.get("bonus_malus_pre_partita", {})

    stamina_map = {g["ID"]: float(g.get("Stamina", 8.0)) * 10.0 for g in convocati}
    cartellini_map = {g["ID"]: 0 for g in convocati}

    titolari_ids = [g["ID"] for g in convocati[:7]]
    panchina_ids = [g["ID"] for g in convocati[7:14]]

    mazzo_iniziale = carte_questionario_iniziale() + [g["Carta"] for g in convocati]

    partita_state = {
        "chiave": chiave_match,
        "casa": match_utente["casa"],
        "trasferta": match_utente["trasferta"],
        "sq_utente": stato["sq_utente"],
        "avversaria": avversaria,
        "forza_avversaria": float(stato["forza_map"].get(avversaria, 76)),
        "blocco_corrente": 1,
        "totale_blocchi": 6,
        "gol_utente": 0,
        "gol_avversaria": 0,
        "completata": False,
        "convocati": convocati,
        "titolari_ids": titolari_ids,
        "panchina_ids": panchina_ids,
        "stamina_map": stamina_map,
        "cartellini_map": cartellini_map,
        "carte_disponibili": mazzo_iniziale,
        "carte_giocate_ids": [],
        "carta_attiva_blocco": None,
        "morale_match": morale_base,
        "ordine_match": round(70.0 + float(bm_pre.get("ordine", 0.0)) * 4.0, 1),
        "bonus_pre": bm_pre,
        "cronaca_blocchi": [],
        "eventi_marcatori": [],
        "eventi_assist": [],
        "gialli_squadra": 0,
        "rossi_squadra": 0,
    }
    st.session_state.partita_blocchi_state = partita_state
    return partita_state


def _parametri_dinamici_squadra(ps):
    by_id = {g["ID"]: g for g in ps["convocati"]}
    in_campo = [by_id[gid] for gid in ps["titolari_ids"] if gid in by_id]
    if not in_campo:
        in_campo = ps["convocati"][:7]

    media_ovr = sum(g["OVR"] for g in in_campo) / len(in_campo)
    media_stamina = sum(ps["stamina_map"].get(g["ID"], 70.0) for g in in_campo) / len(in_campo)

    bm_pre = ps.get("bonus_pre", {})
    carta = ps.get("carta_attiva_blocco")

    att = (media_ovr - 70.0) * 0.45 + float(bm_pre.get("att", 0.0)) + (float(carta["att"]) if carta else 0.0)
    dif = (media_ovr - 70.0) * 0.45 + float(bm_pre.get("dif", 0.0)) + (float(carta["dif"]) if carta else 0.0)

    morale = float(ps["morale_match"])
    ordine = float(ps["ordine_match"]) + (morale - 70.0) * 0.12 + (float(carta["ordine"]) if carta else 0.0)

    # Impatto trasversale di Ordine e Morale su precisione, tenuta, fatica e disciplina
    fattore_qualita = (ordine - 70.0) * 0.015 + (morale - 70.0) * 0.015 + (media_stamina - 65.0) * 0.004
    precisione_off = max(0.65, min(1.35, 1.0 + fattore_qualita * 0.7))
    tenuta_dif = max(0.65, min(1.35, 1.0 + fattore_qualita * 0.8))
    consumo_blocco = max(
        4.0,
        11.0
        + float(bm_pre.get("consumo", 0.0)) * 40.0
        + (float(carta["consumo"]) * 40.0 if carta else 0.0)
        - max(-3.0, min(3.0, (ordine - 70.0) * 0.08 + (morale - 70.0) * 0.06)),
    )
    rischio_cartellino = max(0.05, min(0.65, 0.22 - (ordine - 70.0) * 0.005 - (morale - 70.0) * 0.004 + ps["rossi_squadra"] * 0.08))

    return {
        "in_campo": in_campo,
        "att": round(att, 2),
        "dif": round(dif, 2),
        "ordine": round(ordine, 1),
        "morale": round(morale, 1),
        "media_stamina": round(media_stamina, 1),
        "precisione_off": round(precisione_off, 2),
        "tenuta_dif": round(tenuta_dif, 2),
        "consumo_blocco": round(consumo_blocco, 1),
        "rischio_cartellino": round(rischio_cartellino, 2),
    }


def _simula_blocco_corrente(ps, stato):
    blocco = ps["blocco_corrente"]
    rng = random.Random(hash((ps["chiave"], blocco, ps["gol_utente"], ps["gol_avversaria"])) & 0xFFFFFFFF)
    dyn = _parametri_dinamici_squadra(ps)

    for g in dyn["in_campo"]:
        gid = g["ID"]
        stamina_att = ps["stamina_map"].get(gid, 70.0)
        ps["stamina_map"][gid] = round(max(10.0, stamina_att - dyn["consumo_blocco"]), 1)

    forza_ut = 70.0 + dyn["att"] * 2.2 + dyn["dif"] * 1.8 + (dyn["ordine"] - 70.0) * 0.35 + (dyn["morale"] - 70.0) * 0.3
    forza_avv = ps["forza_avversaria"] + (0.6 if blocco >= 5 else 0.0)

    delta_ut = (forza_ut - forza_avv) / 14.0 * dyn["precisione_off"]
    delta_avv = (forza_avv - forza_ut) / 14.0 / dyn["tenuta_dif"]

    gol_u_blocco = max(0, int(round(rng.gauss(0.42 + delta_ut * 0.45, 0.65))))
    gol_a_blocco = max(0, int(round(rng.gauss(0.38 + delta_avv * 0.45, 0.65))))

    # Evita pareggio se all'ultimo blocco di coppa/playoff
    if blocco == ps["totale_blocchi"] and stato["struttura"]["tipo"] == "coppa":
        if ps["gol_utente"] + gol_u_blocco == ps["gol_avversaria"] + gol_a_blocco:
            if rng.random() < 0.5 + max(-0.3, min(0.3, delta_ut * 0.2)):
                gol_u_blocco += 1
            else:
                gol_a_blocco += 1

    ps["gol_utente"] += gol_u_blocco
    ps["gol_avversaria"] += gol_a_blocco

    marcatori_blocco = []
    for _ in range(gol_u_blocco):
        pesi = [4.0 if g["Ruolo"] == "ATT" else (2.5 if g["Ruolo"] == "CC" else 1.2) for g in dyn["in_campo"]]
        marcatore = rng.choices(dyn["in_campo"], weights=pesi, k=1)[0]
        ps["eventi_marcatori"].append((marcatore["Nome"], ps["sq_utente"]))
        assist_txt = ""
        if len(dyn["in_campo"]) > 1 and rng.random() < 0.72:
            altri = [g for g in dyn["in_campo"] if g["ID"] != marcatore["ID"]]
            assistman = rng.choice(altri)
            ps["eventi_assist"].append((assistman["Nome"], ps["sq_utente"]))
            assist_txt = f" (assist {assistman['Nome']})"
        marcatori_blocco.append(f"⚽ Gol di **{marcatore['Nome']}**{assist_txt}!")

    for _ in range(gol_a_blocco):
        marcatori_blocco.append(f"🚨 Gol di **{ps['avversaria']}**.")

    # Cartellini legati a ordine e morale
    note_disciplina = []
    if rng.random() < dyn["rischio_cartellino"]:
        ammonito = rng.choice(dyn["in_campo"])
        ps["cartellini_map"][ammonito["ID"]] = ps["cartellini_map"].get(ammonito["ID"], 0) + 1
        ps["gialli_squadra"] += 1
        ps["ordine_match"] = round(max(35.0, ps["ordine_match"] - 1.5), 1)
        note_disciplina.append(f"🟨 Ammonito **{ammonito['Nome']}** (tensione/ordine).")

    # Aggiornamento morale di gara e overall
    var_morale = (gol_u_blocco - gol_a_blocco) * 2.5 + (0.8 if dyn["ordine"] >= 72 else -0.8) - len(note_disciplina) * 1.2
    ps["morale_match"] = round(max(30.0, min(98.0, ps["morale_match"] + var_morale)), 1)
    st.session_state.morale_overall = round(max(30.0, min(98.0, float(st.session_state.morale_overall) + var_morale * 0.6)), 1)

    carta_usata_txt = f"Carta attiva: *{ps['carta_attiva_blocco']['titolo']}* · " if ps.get("carta_attiva_blocco") else ""
    dettagli = marcatori_blocco + note_disciplina
    if not dettagli:
        dettagli.append(f"Blocco combattuto (Ordine {dyn['ordine']:.0f}, Morale {dyn['morale']:.0f}, Stamina media {dyn['media_stamina']:.0f}%).")

    ps["cronaca_blocchi"].append(
        {
            "blocco": blocco,
            "parziale": f"{ps['gol_utente']} - {ps['gol_avversaria']}",
            "sintesi": f"{carta_usata_txt}" + " | ".join(dettagli),
        }
    )

    # Consuma la carta giocata nel blocco e passa al successivo
    ps["carta_attiva_blocco"] = None
    if blocco >= ps["totale_blocchi"]:
        ps["completata"] = True
        _salva_risultato_finale_in_torneo(ps, stato)
    else:
        ps["blocco_corrente"] += 1


def _salva_risultato_finale_in_torneo(ps, stato):
    from torneo_live import _controlla_avanzamento_turno, _turno_attivo_e_partite

    _, partite_turno, _ = _turno_attivo_e_partite(stato)
    for m in partite_turno:
        if not m["giocata"] and ps["sq_utente"] in (m["casa"], m["trasferta"]):
            if m["casa"] == ps["sq_utente"]:
                m["gol_casa"] = ps["gol_utente"]
                m["gol_trasferta"] = ps["gol_avversaria"]
            else:
                m["gol_trasferta"] = ps["gol_utente"]
                m["gol_casa"] = ps["gol_avversaria"]
            m["giocata"] = True

    for nome_m, sq_m in ps["eventi_marcatori"]:
        chiave_m = (nome_m, sq_m)
        stato["marcatori"][chiave_m] = stato["marcatori"].get(chiave_m, 0) + 1

    for nome_a, sq_a in ps["eventi_assist"]:
        chiave_a = (nome_a, sq_a)
        stato["assist"][chiave_a] = stato["assist"].get(chiave_a, 0) + 1

    # Aggiorna malcontento dei giocatori forti se la gara è andata male o con morale basso
    if ps["gol_utente"] < ps["gol_avversaria"] or ps["morale_match"] < 55.0:
        malc_map = st.session_state.setdefault("malcontento_giocatori", {})
        for g in ps["convocati"]:
            if g["OVR"] >= 79 and g["ID"] != 0 and ps["gol_utente"] < ps["gol_avversaria"]:
                malc_map[g["ID"]] = malc_map.get(g["ID"], 0) + 1

    _controlla_avanzamento_turno(stato)


def render_partita_a_blocchi(vai_a_step):
    stato = st.session_state.get("torneo_live")
    if not stato:
        vai_a_step(7)
        return

    from disponibilita_pre_partita import _trova_prossima_partita_utente

    titolo_turno, match_utente = _trova_prossima_partita_utente(stato)
    if not match_utente:
        ps_esistente = st.session_state.get("partita_blocchi_state")
        if ps_esistente and ps_esistente.get("completata"):
            ps = ps_esistente
        else:
            st.info("Nessuna partita attiva da simulare a blocchi in questo momento.")
            if st.button("← Torna al Torneo"):
                vai_a_step(7)
            return
    else:
        avversaria = match_utente["trasferta"] if match_utente["casa"] == stato["sq_utente"] else match_utente["casa"]
        chiave_match = (stato["nome_torneo"], stato["giornata_corrente"], titolo_turno, match_utente["casa"], match_utente["trasferta"])
        ps = st.session_state.get("partita_blocchi_state")
        if not ps or ps.get("chiave") != chiave_match:
            ps = _inizializza_stato_partita_blocchi(chiave_match, match_utente, avversaria, stato)

    dyn = _parametri_dinamici_squadra(ps)

    st.markdown('<span class="step-badge">Matchday · Simulazione a Blocchi, Carte & Cambi</span>', unsafe_allow_html=True)
    st.header(f"⚽ {ps['casa']} {ps['gol_utente']} - {ps['gol_avversaria']} {ps['trasferta']}")
    st.caption(
        f"{stato['nome_torneo']} · {titolo_turno or 'Turno completato'} · "
        f"Blocco {min(ps['blocco_corrente'], ps['totale_blocchi'])}/{ps['totale_blocchi']} · "
        f"Morale Overall Squadra: {st.session_state.get('morale_overall', 70.0):.1f}"
    )

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("ATT Effettivo", f"{dyn['att']:+.1f}")
    m2.metric("DIF Effettiva", f"{dyn['dif']:+.1f}")
    m3.metric("Ordine Squadra", f"{dyn['ordine']:.0f}")
    m4.metric("Morale Match", f"{dyn['morale']:.1f}")
    m5.metric("Stamina Media", f"{dyn['media_stamina']:.0f}%")

    st.caption(
        f"Impatto Ordine/Morale → Precisione off.: x{dyn['precisione_off']:.2f} · "
        f"Tenuta dif.: x{dyn['tenuta_dif']:.2f} · Consumo/blocco: {dyn['consumo_blocco']:.1f} · "
        f"Rischio cartellino: {int(dyn['rischio_cartellino'] * 100)}%"
    )

    if not ps["completata"]:
        st.markdown("---")
        c_carte, c_cambi = st.columns([1.2, 1.2])

        # 1. GIOCARE UNA CARTA (QUESTIONARIO O TRATTO GIOCATORE)
        with c_carte:
            st.markdown("### 🃏 Gioca una Carta (Questionario o Tratto Giocatore)")
            carte_disp = [c for c in ps["carte_disponibili"] if c["id"] not in ps["carte_giocate_ids"]]
            if ps.get("carta_attiva_blocco"):
                st.success(f"Carta pronta per il Blocco {ps['blocco_corrente']}: **{ps['carta_attiva_blocco']['titolo']}**")

            if carte_disp:
                opzioni_carte = {
                    f"[{c['rarita']} · Pot. {c['potenza']}] {c['titolo']} ({c['origine']})": c["id"]
                    for c in carte_disp
                }
                scelta_c_lbl = st.selectbox("Seleziona carta", options=list(opzioni_carte.keys()), key=f"sel_carta_{ps['blocco_corrente']}")
                carta_sel = next(c for c in carte_disp if c["id"] == opzioni_carte[scelta_c_lbl])
                st.caption(carta_sel["descrizione"])
                if st.button("✨ Attiva Carta per il prossimo blocco", key=f"btn_carta_{ps['blocco_corrente']}"):
                    ps["carta_attiva_blocco"] = carta_sel
                    ps["carte_giocate_ids"].append(carta_sel["id"])
                    st.rerun()
            else:
                st.caption("Hai già giocato tutte le carte disponibili in questo match.")

        # 2. CAMBI TRA I 7 IN CAMPO E LA PANCHINA (LISTA 14)
        with c_cambi:
            st.markdown("### 🔄 Cambi (7 in campo ↔ Panchina Lista 14)")
            by_id = {g["ID"]: g for g in ps["convocati"]}
            in_campo_list = [by_id[gid] for gid in ps["titolari_ids"] if gid in by_id]
            panchina_list = [by_id[gid] for gid in ps["panchina_ids"] if gid in by_id]

            if in_campo_list and panchina_list:
                esce_lbl = st.selectbox(
                    "Giocatore in campo da sostituire",
                    options=[f"[{g['Ruolo']}] {g['Nome']} (Stam {ps['stamina_map'].get(g['ID'], 70):.0f}%)" for g in in_campo_list],
                    key=f"esce_{ps['blocco_corrente']}",
                )
                entra_lbl = st.selectbox(
                    "Subentrante dalla panchina",
                    options=[f"[{g['Ruolo']}] {g['Nome']} (OVR {g['OVR']} · Stam {ps['stamina_map'].get(g['ID'], 70):.0f}%)" for g in panchina_list],
                    key=f"entra_{ps['blocco_corrente']}",
                )
                if st.button("🔁 Effettua Cambio", key=f"btn_cambio_{ps['blocco_corrente']}"):
                    idx_out = [
                        f"[{g['Ruolo']}] {g['Nome']} (Stam {ps['stamina_map'].get(g['ID'], 70):.0f}%)" for g in in_campo_list
                    ].index(esce_lbl)
                    idx_in = [
                        f"[{g['Ruolo']}] {g['Nome']} (OVR {g['OVR']} · Stam {ps['stamina_map'].get(g['ID'], 70):.0f}%)" for g in panchina_list
                    ].index(entra_lbl)

                    g_out = in_campo_list[idx_out]
                    g_in = panchina_list[idx_in]
                    ps["titolari_ids"][idx_out] = g_in["ID"]
                    ps["panchina_ids"][idx_in] = g_out["ID"]
                    st.toast(f"Cambio effettuato: entra {g_in['Nome']} al posto di {g_out['Nome']}.")
                    st.rerun()
            else:
                st.caption("Nessun cambio disponibile in panchina.")

        st.markdown("---")
        c_sim1, c_sim_all = st.columns([2, 1])
        with c_sim1:
            if st.button(f"▶️ Simula Blocco {ps['blocco_corrente']}/{ps['totale_blocchi']}", type="primary"):
                _simula_blocco_corrente(ps, stato)
                st.rerun()
        with c_sim_all:
            if st.button("⏩ Simula fino a fine gara"):
                while not ps["completata"]:
                    _simula_blocco_corrente(ps, stato)
                st.rerun()
    else:
        st.success(
            f"Partita conclusa: **{ps['casa']} {ps['gol_utente']} - {ps['gol_avversaria']} {ps['trasferta']}**. "
            f"Morale Overall aggiornato a **{st.session_state.get('morale_overall', 70.0):.1f}**."
        )

    # Stato giocatori in campo e panchina con tratto e carta
    st.markdown("### 👥 Rosa in Lista 14 (Tratto Caratteristico, Carta & Stamina)")
    righe_rosa = []
    for g in ps["convocati"]:
        gid = g["ID"]
        in_campo_flag = "🟢 In campo" if gid in ps["titolari_ids"] else "🪑 Panchina"
        carta_g = g["Carta"]
        righe_rosa.append(
            {
                "Stato": in_campo_flag,
                "Ruolo": g["Ruolo"],
                "Nome": g["Nome"],
                "OVR": g["OVR"],
                "Stamina %": round(ps["stamina_map"].get(gid, 70.0), 1),
                "Tratto": g["Tratto"],
                "Carta": f"{carta_g['titolo']} ({carta_g['rarita']} · P{carta_g['potenza']})",
            }
        )
    st.dataframe(pd.DataFrame(righe_rosa), use_container_width=True, hide_index=True)

    # Cronaca a blocchi
    st.markdown("### 📜 Cronaca a Blocchi")
    if ps["cronaca_blocchi"]:
        for item in ps["cronaca_blocchi"]:
            st.write(f"**Blocco {item['blocco']}** (Parziale `{item['parziale']}`) — {item['sintesi']}")
    else:
        st.caption("La gara non è ancora iniziata: gioca una carta, fai cambi o simula il Blocco 1.")

    st.markdown("")
    if st.button("← Torna al Torneo"):
        vai_a_step(7)
