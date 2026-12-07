import random
import pandas as pd
import streamlit as st
from dati_regole import ORDINE_RUOLI, calcola_stato_completo, genera_pool_40
from motore_partita import carta_giocatore_deterministica, descrivi_beneficio_carta, ottieni_tratto_giocatore
from step_torneo import ottieni_rivali_configurati


def _assicura_rosa_e_staff_completi():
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

    posti_rosa = 19 if is_gioc_all else 20
    scelti_ids = [gid for gid in d_sr.get("scelti_ids", []) if gid in by_id][:posti_rosa]
    if len(scelti_ids) < posti_rosa:
        mancanti = posti_rosa - len(scelti_ids)
        rimasti_ovr = sorted(
            [g for g in pool_40 if g["ID"] not in scelti_ids],
            key=lambda x: x["OVR"],
            reverse=True,
        )[:mancanti]
        scelti_ids.extend([g["ID"] for g in rimasti_ovr])
        d_sr["scelti_ids"] = scelti_ids

    restanti_staff = sorted(
        [g for g in pool_40 if g["ID"] not in scelti_ids],
        key=lambda x: x["Skill Staff"],
        reverse=True,
    )
    usati_staff = set()
    for chiave_ruolo in ["vice_id", "pres_id", "resp_id"]:
        curr = d_sr.get(chiave_ruolo)
        if curr in by_id and curr not in scelti_ids and curr not in usati_staff:
            usati_staff.add(curr)
        else:
            candidato = next((g["ID"] for g in restanti_staff if g["ID"] not in usati_staff), None)
            d_sr[chiave_ruolo] = candidato
            if candidato is not None:
                usati_staff.add(candidato)

    rosa = []
    if scheda_ag:
        rosa.append(dict(scheda_ag))
    for gid in scelti_ids:
        if gid in by_id:
            rosa.append(dict(by_id[gid]))

    for g in rosa:
        g["Tratto"] = ottieni_tratto_giocatore(g)
        g["Carta"] = carta_giocatore_deterministica(g)

    rosa.sort(key=lambda g: (0 if g["ID"] == 0 else 1, ORDINE_RUOLI.get(g["Ruolo"], 9), -g["OVR"]))

    staff_membri = []
    for ruolo_chiave, etichetta_ruolo in [
        ("vice_id", "Vice-allenatore"),
        ("pres_id", "Presidente"),
        ("resp_id", "Responsabile"),
    ]:
        m = by_id.get(d_sr.get(ruolo_chiave))
        if m:
            staff_membri.append(
                {
                    "id": f"staff_{ruolo_chiave}",
                    "player_id": m["ID"],
                    "Ruolo Staff": etichetta_ruolo,
                    "Nome": m["Nome"],
                    "Skill Staff": int(m["Skill Staff"]),
                }
            )

    return rosa, staff_membri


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


def _info_avversaria(avversaria, stato, staff_membri):
    d_tor = st.session_state.data_torneo
    rivali = ottieni_rivali_configurati(d_tor, stato["sq_utente"])
    riv_map = {r["Squadra"]: r for r in rivali}
    dati_riv = riv_map.get(
        avversaria,
        {
            "Squadra": avversaria,
            "Modulo": "3-2-1",
            "Stile": "Equilibrata",
            "Forza Rosa": stato["forza_map"].get(avversaria, 76),
            "ATT": "+0.0",
            "DIF": "+0.0",
            "Ordine": "+0.0",
        },
    )

    partite_precedenti = []
    if stato["struttura"]["tipo"] == "coppa":
        for t in stato["struttura"]["turni"]:
            for m in t["partite"]:
                if m["giocata"] and avversaria in (m["casa"], m["trasferta"]):
                    partite_precedenti.append(f"{t['nome_turno']}: {m['casa']} {m['gol_casa']}-{m['gol_trasferta']} {m['trasferta']}")
    else:
        for idx_g, g in enumerate(stato["struttura"]["giornate"], start=1):
            for m in g:
                if m["giocata"] and avversaria in (m["casa"], m["trasferta"]):
                    partite_precedenti.append(f"G{idx_g}: {m['casa']} {m['gol_casa']}-{m['gol_trasferta']} {m['trasferta']}")

    posizione_txt = "Tabellone Coppa"
    if stato["struttura"]["tipo"] != "coppa":
        from torneo_live import _calcola_classifica
        classifica = _calcola_classifica(stato)
        pos_row = next((r for r in classifica if r["Squadra"] == avversaria), None)
        if pos_row:
            posizione_txt = f"{pos_row['Pos']}° posto ({pos_row['Pt']} pt · {pos_row['V']}V {pos_row['N']}N {pos_row['P']}P)"

    skill_values = [s["Skill Staff"] for s in staff_membri]
    skill_media = round(sum(skill_values) / len(skill_values), 1) if skill_values else 0.0
    skill_max = max(skill_values) if skill_values else 0

    if skill_media >= 84:
        livello_report = 3
    elif skill_media >= 75:
        livello_report = 2
    elif skill_media >= 65:
        livello_report = 1
    else:
        livello_report = 0

    giocatori_riv = stato["rose_rivali"].get(avversaria, [])
    top_giocatori = [f"{g['Nome']} ({g['Ruolo']})" for g in giocatori_riv[:3]]

    return {
        "dati_riv": dati_riv,
        "posizione_txt": posizione_txt,
        "partite_precedenti": partite_precedenti,
        "skill_media": skill_media,
        "skill_max": skill_max,
        "livello_report": livello_report,
        "top_giocatori": top_giocatori,
    }


def _estrai_stato_iniziale_giocatore(g, rng):
    if g["ID"] == 0:
        return "Disponibile"
    estrazione = rng.random()
    if estrazione < 0.48:
        return "Disponibile"
    if estrazione < 0.60:
        return "Infortunato"
    if estrazione < 0.82:
        return rng.choice(["Impegno lavorativo", "Impegno di famiglia"])
    return "Non vuole venire"


def _assicura_stato_disponibilita(rosa, chiave_turno):
    if "stato_disponibilita_turno" not in st.session_state:
        st.session_state.stato_disponibilita_turno = {}
    if "malcontento_giocatori" not in st.session_state:
        st.session_state.malcontento_giocatori = {}
    if "log_impatti_pre_partita" not in st.session_state:
        st.session_state.log_impatti_pre_partita = {}

    rng = random.Random(hash(chiave_turno) & 0xFFFFFFFF)
    if st.session_state.stato_disponibilita_turno.get("chiave") == chiave_turno:
        mappa = st.session_state.stato_disponibilita_turno.get("mappa", {})
    else:
        mappa = {}

    for g in rosa:
        gid = g["ID"]
        if gid not in mappa or not isinstance(mappa[gid], dict):
            mappa[gid] = {
                "stato": _estrai_stato_iniziale_giocatore(g, rng),
                "parlato_presidente": None,
                "tentativi_presidente": 0,
            }

    non_ag = [g for g in rosa if g["ID"] != 0]
    impegni_labels = ("Impegno lavorativo", "Impegno di famiglia")
    indisp_labels = ("Infortunato",) + impegni_labels

    if len(non_ag) >= 4:
        indisp_attuali = [g for g in non_ag if mappa[g["ID"]]["stato"] in indisp_labels]
        if len(indisp_attuali) < 2:
            for idx, g in enumerate(non_ag[:2]):
                mappa[g["ID"]]["stato"] = "Infortunato" if idx == 0 else rng.choice(impegni_labels)
                mappa[g["ID"]]["parlato_presidente"] = None
            indisp_attuali = [g for g in non_ag if mappa[g["ID"]]["stato"] in indisp_labels]

        if not any(mappa[g["ID"]]["stato"] in impegni_labels for g in indisp_attuali):
            sostituto = next((g for g in non_ag if mappa[g["ID"]]["stato"] == "Infortunato"), indisp_attuali[0])
            mappa[sostituto["ID"]]["stato"] = rng.choice(impegni_labels)
            mappa[sostituto["ID"]]["parlato_presidente"] = None

        riluttanti_attuali = [g for g in non_ag if mappa[g["ID"]]["stato"] == "Non vuole venire"]
        if len(riluttanti_attuali) < 2:
            for g in reversed(non_ag):
                if mappa[g["ID"]]["stato"] == "Disponibile":
                    mappa[g["ID"]]["stato"] = "Non vuole venire"
                    mappa[g["ID"]]["parlato_presidente"] = None
                    riluttanti_attuali.append(g)
                    if len(riluttanti_attuali) >= 2:
                        break

    st.session_state.stato_disponibilita_turno = {"chiave": chiave_turno, "mappa": mappa}
    return mappa


def _probabilita_convincimento_presidente(giocatore, skill_pres, malcontento):
    base = 0.25 + (skill_pres - 60) * 0.012
    pen_ovr = -0.14 if giocatore["OVR"] >= 79 else (-0.07 if giocatore["OVR"] >= 75 else 0.0)
    pen_malc = -0.10 * malcontento
    return round(max(0.10, min(0.75, base + pen_ovr + pen_malc)), 2)


def _calcola_bonus_malus_lista14(giocatori_convocati, staff_convocati, stato_presidente_effetti):
    bonus_att = 0.0
    bonus_dif = 0.0
    bonus_ordine = 0.0
    delta_consumo = 0.0
    dettagli = []

    if giocatori_convocati:
        media_ovr = sum(g["OVR"] for g in giocatori_convocati) / len(giocatori_convocati)
        if media_ovr >= 78.5:
            bonus_att += 1.0
            bonus_dif += 0.5
            dettagli.append(f"Convocati di alto livello (OVR medio {media_ovr:.1f}) → +1.0 ATT, +0.5 DIF")
        elif media_ovr < 74.5:
            bonus_ordine -= 0.5
            dettagli.append(f"Convocati con OVR medio contenuto ({media_ovr:.1f}) → -0.5 Ordine")

    for s in staff_convocati:
        ruolo_s = s["Ruolo Staff"]
        skill_s = s["Skill Staff"]
        extra_skill = 0.5 if skill_s >= 80 else 0.0
        if ruolo_s == "Vice-allenatore":
            val = round(1.0 + extra_skill, 1)
            bonus_ordine += val
            delta_consumo -= 0.02
            dettagli.append(f"Vice-allenatore ({s['Nome']}) in lista 14 → +{val:.1f} Ordine, -0.02 Consumo/Az")
        elif ruolo_s == "Presidente":
            val = round(0.5 + extra_skill, 1)
            bonus_ordine += val
            dettagli.append(f"Presidente ({s['Nome']}) in lista 14 → +{val:.1f} Ordine")
        elif ruolo_s == "Responsabile":
            val = round(0.5 + extra_skill, 1)
            bonus_dif += val
            delta_consumo -= 0.02
            dettagli.append(f"Responsabile ({s['Nome']}) in lista 14 → +{val:.1f} DIF, -0.02 Consumo/Az")

    convinti = stato_presidente_effetti.get("convinti", 0)
    rifiuti = stato_presidente_effetti.get("rifiuti", 0)
    if convinti > 0:
        pen_ord = round(-1.2 * convinti, 1)
        bonus_ordine += pen_ord
        dettagli.append(
            f"Giocatore/i convinto/i dal Presidente ({convinti}) → {pen_ord:+.1f} Ordine (malus spogliatoio per aver supplicato)"
        )
    if rifiuti > 0:
        b_ord = round(0.5 * min(rifiuti, 2), 1)
        bonus_ordine += b_ord
        dettagli.append(
            f"Rifiuto/i non assecondato/i ({rifiuti}) → +{b_ord:.1f} Ordine (gruppo compatto, ma perdi il giocatore)"
        )

    return {
        "att": round(bonus_att, 2),
        "dif": round(bonus_dif, 2),
        "ordine": round(bonus_ordine, 2),
        "consumo": round(delta_consumo, 2),
        "dettagli": dettagli,
    }


def render_disponibilita_pre_partita(vai_a_step):
    stato = st.session_state.get("torneo_live")
    if not stato:
        vai_a_step(7)
        return

    st.markdown('<span class="step-badge">Pre-Partita · Recap, Disponibilità & Lista 14</span>', unsafe_allow_html=True)
    titolo_turno, match_utente = _trova_prossima_partita_utente(stato)
    rosa, staff_membri = _assicura_rosa_e_staff_completi()

    if not match_utente:
        st.info("La tua squadra non ha una partita in programma in questo momento. Torna alla schermata del torneo.")
        if st.button("← Torna al Torneo"):
            vai_a_step(7)
        return

    avversaria = match_utente["trasferta"] if match_utente["casa"] == stato["sq_utente"] else match_utente["casa"]
    chiave_turno = (stato["nome_torneo"], stato["giornata_corrente"], titolo_turno, avversaria)
    mappa_disp = _assicura_stato_disponibilita(rosa, chiave_turno)
    log_turno = st.session_state.log_impatti_pre_partita.setdefault(chiave_turno, [])

    # Notifica evidente dell'ultimo intervento del Presidente
    ultima_notif = st.session_state.get("ultima_notifica_presidente")
    if ultima_notif and ultima_notif.get("chiave") == chiave_turno:
        if ultima_notif["tipo"] == "convinto":
            st.success(f"🔔 **Esito Presidente:** {ultima_notif['testo']}")
        else:
            st.warning(f"🔔 **Esito Presidente:** {ultima_notif['testo']}")

    info_avv = _info_avversaria(avversaria, stato, staff_membri)
    liv = info_avv["livello_report"]

    st.header(f"🔍 Recap Avversaria — {avversaria}")
    st.caption(
        f"{stato['nome_torneo']} · {titolo_turno} · "
        f"Staff attuale (rinuncia a giocatori in rosa): Skill media {info_avv['skill_media']} (max {info_avv['skill_max']}) · "
        f"Livello report sbloccato: {liv}/3"
    )

    c_r1, c_r2 = st.columns([1.25, 1.25])
    with c_r1:
        st.markdown(
            f'<div class="club-card">'
            f'<div class="club-role-label">Dati Base (Sempre Visibili)</div>'
            f'<strong>Avversaria:</strong> {avversaria}<br>'
            f'<strong>Posizione / Stato:</strong> {info_avv["posizione_txt"]}<br>'
            f'<strong>Partite giocate:</strong> {len(info_avv["partite_precedenti"])}'
            f'</div>',
            unsafe_allow_html=True,
        )
        if info_avv["partite_precedenti"]:
            st.markdown("**Partite precedenti nel torneo:**")
            for p_txt in info_avv["partite_precedenti"]:
                st.caption(f"• {p_txt}")
        else:
            st.caption("Nessuna partita precedente disputata in questo torneo.")

    with c_r2:
        st.markdown("**Intelligence dello Staff (cosa vedi e cosa è bloccato):**")
        if liv >= 1:
            st.write(f"✅ **Modulo & Stile:** `{info_avv['dati_riv']['Modulo']}` · {info_avv['dati_riv']['Stile']}")
        else:
            st.write(f"🔒 **Modulo & Stile:** *Non visibile* — serve Staff con Skill media ≥ **65** (attuale: {info_avv['skill_media']})")

        if liv >= 2:
            st.write(
                f"✅ **Forza & Valori:** Forza Rosa **{info_avv['dati_riv']['Forza Rosa']}** · "
                f"ATT `{info_avv['dati_riv']['ATT']}` / DIF `{info_avv['dati_riv']['DIF']}` / Ordine `{info_avv['dati_riv']['Ordine']}`"
            )
        else:
            st.write(f"🔒 **Forza & Valori stimati:** *Non visibile* — serve Staff con Skill media ≥ **75** (attuale: {info_avv['skill_media']})")

        if liv >= 3:
            st.write(f"✅ **Giocatori chiave osservati:** {', '.join(info_avv['top_giocatori'])}")
        else:
            st.write(f"🔒 **Giocatori chiave avversari:** *Non visibile* — serve Staff con Skill media ≥ **84** (attuale: {info_avv['skill_media']})")

    st.markdown("---")

    st.markdown("### 📋 Disponibilità della Rosa, Carta in Dote & Intervento del Presidente")
    st.caption(
        "• **Non possono venire** (Infortunato, Impegno lavorativo o Impegno di famiglia): nessuna azione possibile, restano fuori.\n"
        "• **Non vuole venire**: il Presidente può provare a convincerlo in base a criterio (Skill Presidente, OVR e malcontento)."
    )

    convinti_count = 0
    rifiuti_count = 0
    righe_disp = []
    riluttanti_da_gestire = []

    for g in rosa:
        gid = g["ID"]
        info_g = mappa_disp.get(gid) or {"stato": "Disponibile", "parlato_presidente": None, "tentativi_presidente": 0}
        stato_corrente = info_g.get("stato", "Disponibile")
        esito_pres = info_g.get("parlato_presidente")
        malc = st.session_state.malcontento_giocatori.get(gid, 0)
        carta_g = g["Carta"]

        if stato_corrente == "Non vuole venire":
            if esito_pres == "Convinto":
                stato_effettivo = "Non vuole venire → Convinto dal Presidente"
                convocabile = True
                convinti_count += 1
            elif esito_pres == "Rifiuta":
                stato_effettivo = "Non vuole venire → Ha rifiutato (Resta a casa)"
                convocabile = False
                rifiuti_count += 1
            else:
                stato_effettivo = "Non vuole venire"
                convocabile = False
                riluttanti_da_gestire.append(g)
        elif stato_corrente == "Disponibile":
            stato_effettivo = "Disponibile"
            convocabile = True
        else:
            stato_effettivo = f"Non può venire ({stato_corrente})"
            convocabile = False

        nota_stato = "— (nessuna azione possibile)"
        if stato_corrente == "Non vuole venire":
            if esito_pres == "Convinto":
                nota_stato = "Convocabile, ma -1.2 Ordine spogliatoio"
            elif esito_pres == "Rifiuta":
                nota_stato = "Fuori; +0.5 Ordine gruppo" + (" · Cessione a rischio" if malc > 0 else "")
            else:
                nota_stato = "Può parlare il Presidente"

        righe_disp.append(
            {
                "Ruolo": g["Ruolo"],
                "Nome": g["Nome"],
                "OVR": g["OVR"],
                "Tratto": g["Tratto"],
                "Carta in Dote": f"{carta_g['titolo']} ({carta_g['rarita']} · P{carta_g['potenza']})",
                "Stato": stato_effettivo,
                "Convocabile": "✅ Sì" if convocabile else "❌ No",
                "Malcontento": f"🔥 {malc}" if malc > 0 else "—",
                "Effetto / Azione": nota_stato,
            }
        )

    st.dataframe(pd.DataFrame(righe_disp), use_container_width=True, hide_index=True)

    presidente_membro = next((s for s in staff_membri if s["Ruolo Staff"] == "Presidente"), None)
    st.markdown("#### 🗣️ Intervento del Presidente sui giocatori che non vogliono venire")
    if riluttanti_da_gestire:
        skill_pres = presidente_membro["Skill Staff"] if presidente_membro else 65
        nome_pres = presidente_membro["Nome"] if presidente_membro else "Presidente"
        for g in riluttanti_da_gestire:
            malc = st.session_state.malcontento_giocatori.get(g["ID"], 0)
            prob_conv = _probabilita_convincimento_presidente(g, skill_pres, malc)
            tentativi = mappa_disp[g["ID"]].get("tentativi_presidente", 0)

            col_info, col_act = st.columns([3.1, 1.3])
            with col_info:
                st.write(
                    f"**[{g['Ruolo']}] {g['Nome']}** (OVR {g['OVR']}, Malcontento: {malc}) — "
                    f"Presidente *{nome_pres}* (Skill {skill_pres}) · Prob. convincimento: **{int(prob_conv * 100)}%**"
                )
            with col_act:
                if st.button("🤝 Manda il Presidente", key=f"pres_talk_{g['ID']}_{tentativi}"):
                    mappa_disp[g["ID"]]["tentativi_presidente"] = tentativi + 1
                    rng_p = random.Random(hash((chiave_turno, g["ID"], skill_pres, tentativi + 1)) & 0xFFFFFFFF)
                    if rng_p.random() < prob_conv:
                        mappa_disp[g["ID"]]["parlato_presidente"] = "Convinto"
                        msg = (
                            f"CONVINTI · {g['Nome']} (OVR {g['OVR']}) si è fatto convincere da {nome_pres}: "
                            f"ora è convocabile, ma la squadra subisce -1.2 Ordine per aver supplicato il rientro."
                        )
                        st.session_state.ultima_notifica_presidente = {"chiave": chiave_turno, "tipo": "convinto", "testo": msg}
                        st.toast(msg)
                    else:
                        mappa_disp[g["ID"]]["parlato_presidente"] = "Rifiuta"
                        if g["OVR"] >= 78:
                            nuovo_malc = malc + 1
                            st.session_state.malcontento_giocatori[g["ID"]] = nuovo_malc
                            msg = (
                                f"RIFIUTO · {g['Nome']} (OVR {g['OVR']}) ha rifiutato: resta fuori (+0.5 Ordine di gruppo), "
                                f"ma sale il malcontento ({nuovo_malc}) e cresce il rischio richiesta di cessione."
                            )
                        else:
                            msg = (
                                f"RIFIUTO · {g['Nome']} (OVR {g['OVR']}) ha rifiutato: resta fuori (+0.5 Ordine di gruppo)."
                            )
                        st.session_state.ultima_notifica_presidente = {"chiave": chiave_turno, "tipo": "rifiuto", "testo": msg}
                        st.toast(msg)
                    log_turno.append(msg)
                    st.rerun()
    else:
        st.caption("Nessun giocatore riluttante in attesa del Presidente per questo turno.")

    st.markdown("---")

    st.markdown("### 🎯 Lista Gara (Massimo 14 elementi tra Giocatori e Staff)")
    st.caption("Ogni giocatore convocato porta in dote la sua carta deterministica (legata a tratto, OVR e rarità).")

    giocatori_convocabili = [
        g
        for g in rosa
        if (mappa_disp.get(g["ID"]) or {}).get("stato") == "Disponibile"
        or (
            (mappa_disp.get(g["ID"]) or {}).get("stato") == "Non vuole venire"
            and (mappa_disp.get(g["ID"]) or {}).get("parlato_presidente") == "Convinto"
        )
    ]

    opzioni_gioc = {
        f"[GIOC] [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} · Carta: {g['Carta']['titolo']} ({g['Carta']['rarita']} P{g['Carta']['potenza']})": f"gioc_{g['ID']}"
        for g in giocatori_convocabili
    }
    opzioni_staff = {
        f"[STAFF · {s['Ruolo Staff']}] {s['Nome']} (Skill {s['Skill Staff']})": s["id"]
        for s in staff_membri
    }
    tutte_opzioni = {**opzioni_gioc, **opzioni_staff}
    key_to_label = {v: k for k, v in tutte_opzioni.items()}

    prev_lista14 = st.session_state.get("lista_14_chiavi", [])
    valid_prev = [k for k in prev_lista14 if k in key_to_label][:14]
    if not valid_prev:
        valid_prev = [f"gioc_{g['ID']}" for g in giocatori_convocabili[: min(12, 14)]]

    c_g, c_s = st.columns([2, 1])
    with c_g:
        scelti_gioc_lbl = st.multiselect(
            "Giocatori disponibili / convinti da portare",
            options=list(opzioni_gioc.keys()),
            default=[key_to_label[k] for k in valid_prev if k.startswith("gioc_")],
        )
    with c_s:
        scelti_staff_lbl = st.multiselect(
            "Membri dello Staff da portare in lista (fino a 14 totali)",
            options=list(opzioni_staff.keys()),
            default=[key_to_label[k] for k in valid_prev if k.startswith("staff_")],
        )

    gioc_selezionati_ids = [opzioni_gioc[l] for l in scelti_gioc_lbl]
    staff_selezionati_ids = [opzioni_staff[l] for l in scelti_staff_lbl]
    chiavi_combinate = (gioc_selezionati_ids + staff_selezionati_ids)[:14]

    if len(gioc_selezionati_ids) + len(staff_selezionati_ids) > 14:
        st.warning("Hai superato il limite di 14 elementi: verranno considerati i primi 14 selezionati.")

    gioc_conv_finali = [g for g in giocatori_convocabili if f"gioc_{g['ID']}" in chiavi_combinate]
    staff_conv_finali = [s for s in staff_membri if s["id"] in chiavi_combinate]

    st.info(
        f"**Elementi in lista gara: {len(chiavi_combinate)} / 14** "
        f"({len(gioc_conv_finali)} giocatori + {len(staff_conv_finali)} staff)"
    )

    if gioc_conv_finali:
        with st.expander("🃏 Carte portate in dote dai giocatori in lista (anteprima benefici)", expanded=False):
            for g in gioc_conv_finali:
                st.write(f"• **{g['Nome']}** ({g['Ruolo']} · Tratto *{g['Tratto']}*): {descrivi_beneficio_carta(g['Carta'])}")

    bm = _calcola_bonus_malus_lista14(
        gioc_conv_finali,
        staff_conv_finali,
        {"convinti": convinti_count, "rifiuti": rifiuti_count},
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Bonus/Malus ATT", f"{bm['att']:+.1f}")
    m2.metric("Bonus/Malus DIF", f"{bm['dif']:+.1f}")
    m3.metric("Bonus/Malus Ordine", f"{bm['ordine']:+.1f}")
    m4.metric("Delta Consumo/Az", f"{bm['consumo']:+.2f}")

    st.markdown("#### ⚡ Evidenza Impatti e Cambiamenti")
    tutti_impatti = list(log_turno) + bm["dettagli"]
    if tutti_impatti:
        for item in tutti_impatti:
            st.write(f"• {item}")
    else:
        st.caption("Nessun impatto registrato finora: modifica la lista dei 14 o manda il Presidente a parlare.")

    st.markdown("")
    col_back, col_save = st.columns([1, 3])
    with col_back:
        if st.button("← Torna al Torneo"):
            vai_a_step(7)
    with col_save:
        if st.button(
            "Conferma Lista da 14 e vai alla Partita →",
            type="primary",
            disabled=len(gioc_conv_finali) == 0,
        ):
            st.session_state.lista_14_chiavi = chiavi_combinate
            st.session_state.convocati_ids = [g["ID"] for g in gioc_conv_finali]
            st.session_state.staff_convocato_lista14 = staff_conv_finali
            st.session_state.bonus_malus_pre_partita = bm
            st.session_state.disponibilita_confermata_turno = (stato["giornata_corrente"], titolo_turno)
            vai_a_step(7)
