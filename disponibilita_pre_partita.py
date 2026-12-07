import random
import pandas as pd
import streamlit as st
from dati_regole import ORDINE_RUOLI, calcola_stato_completo, genera_pool_40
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


def _assicura_stato_disponibilita(rosa, chiave_turno):
    if "stato_disponibilita_turno" not in st.session_state:
        st.session_state.stato_disponibilita_turno = {}
    if "malcontento_giocatori" not in st.session_state:
        st.session_state.malcontento_giocatori = {}

    if st.session_state.stato_disponibilita_turno.get("chiave") == chiave_turno:
        mappa = st.session_state.stato_disponibilita_turno["mappa"]
        # Garantisce almeno 2 giocatori "Non vuole venire" se ci sono abbastanza giocatori non-AG
        candidati_non_ag = [g for g in rosa if g["ID"] != 0]
        if len(candidati_non_ag) >= 2 and sum(1 for v in mappa.values() if v["stato"] == "Non vuole venire") == 0:
            for g in candidati_non_ag[-2:]:
                mappa[g["ID"]] = {"stato": "Non vuole venire", "parlato_presidente": None}
        return mappa

    rng = random.Random(hash(chiave_turno) & 0xFFFFFFFF)
    mappa = {}
    for g in rosa:
        if g["ID"] == 0:
            mappa[g["ID"]] = {"stato": "Disponibile", "parlato_presidente": None}
            continue
        estrazione = rng.random()
        if estrazione < 0.56:
            stato_g = "Disponibile"
        elif estrazione < 0.70:
            stato_g = "Infortunato"
        elif estrazione < 0.84:
            stato_g = rng.choice(["Impegno lavorativo", "Impegno di famiglia"])
        else:
            stato_g = "Non vuole venire"

        mappa[g["ID"]] = {"stato": stato_g, "parlato_presidente": None}

    candidati_non_ag = [g for g in rosa if g["ID"] != 0]
    if len(candidati_non_ag) >= 2 and sum(1 for v in mappa.values() if v["stato"] == "Non vuole venire") == 0:
        for g in candidati_non_ag[-2:]:
            mappa[g["ID"]] = {"stato": "Non vuole venire", "parlato_presidente": None}

    st.session_state.stato_disponibilita_turno = {"chiave": chiave_turno, "mappa": mappa}
    return mappa


def _calcola_bonus_malus_lista14(giocatori_convocati, staff_convocati, stato_presidente_effetti):
    bonus_att = 0.0
    bonus_dif = 0.0
    bonus_ordine = 0.0
    delta_consumo = 0.0
    note = []

    if giocatori_convocati:
        media_ovr = sum(g["OVR"] for g in giocatori_convocati) / len(giocatori_convocati)
        if media_ovr >= 78.5:
            bonus_att += 1.0
            bonus_dif += 0.5
            note.append(f"Qualità media convocati elevata ({media_ovr:.1f} OVR): +1.0 ATT, +0.5 DIF.")
        elif media_ovr < 74.5:
            bonus_ordine -= 0.5
            note.append(f"Rosa convocata giovane/leggera ({media_ovr:.1f} OVR): -0.5 Ordine.")

    for s in staff_convocati:
        ruolo_s = s["Ruolo Staff"]
        skill_s = s["Skill Staff"]
        extra_skill = 0.5 if skill_s >= 80 else 0.0
        if ruolo_s == "Vice-allenatore":
            bonus_ordine += round(1.0 + extra_skill, 1)
            delta_consumo -= 0.02
            note.append(f"Vice-allenatore ({s['Nome']}) in lista: +{1.0 + extra_skill:.1f} Ordine, -0.02 consumo/az.")
        elif ruolo_s == "Presidente":
            bonus_ordine += round(0.5 + extra_skill, 1)
            note.append(f"Presidente ({s['Nome']}) in lista: +{0.5 + extra_skill:.1f} Ordine.")
        elif ruolo_s == "Responsabile":
            bonus_dif += round(0.5 + extra_skill, 1)
            delta_consumo -= 0.02
            note.append(f"Responsabile ({s['Nome']}) in lista: +{0.5 + extra_skill:.1f} DIF, -0.02 consumo/az.")

    convinti = stato_presidente_effetti.get("convinti", 0)
    rifiuti = stato_presidente_effetti.get("rifiuti", 0)
    if convinti > 0:
        pen_ord = round(-1.0 * convinti, 1)
        bonus_ordine += pen_ord
        note.append(
            f"Giocatore/i convinto/i dal Presidente ({convinti}): {pen_ord:+.1f} Ordine per aver supplicato il rientro."
        )
    if rifiuti > 0:
        bonus_ordine += round(0.5 * min(rifiuti, 2), 1)
        note.append(
            f"Rifiuto/i affrontato/i a muso duro ({rifiuti}): la squadra fa gruppo (+0.5 Ordine) ma perdi pedine chiave."
        )

    return {
        "att": round(bonus_att, 2),
        "dif": round(bonus_dif, 2),
        "ordine": round(bonus_ordine, 2),
        "consumo": round(delta_consumo, 2),
        "note": note,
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

    # 1. RECAP AVVERSARIA CON EVIDENZA DI CIÒ CHE È SBLOCCATO O BLOCCATO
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

    # 2. DISPONIBILITÀ ROSA + INTERVENTO DEL PRESIDENTE
    st.markdown("### 📋 Disponibilità della Rosa & Intervento del Presidente")
    st.caption(
        "Ogni giocatore può essere Disponibile, Infortunato, avere Impegni (lavoro/famiglia) oppure Non voler venire. "
        "Su chi non vuole venire può intervenire il Presidente."
    )

    convinti_count = 0
    rifiuti_count = 0
    righe_disp = []
    riluttanti_da_gestire = []

    for g in rosa:
        gid = g["ID"]
        info_g = mappa_disp[gid]
        stato_corrente = info_g["stato"]
        esito_pres = info_g["parlato_presidente"]

        if stato_corrente == "Non vuole venire":
            if esito_pres == "Convinto":
                stato_effettivo = "Convinto dal Presidente"
                convocabile = True
                convinti_count += 1
            elif esito_pres == "Rifiuta":
                stato_effettivo = "Ha rifiutato (Resta a casa)"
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
            stato_effettivo = stato_corrente
            convocabile = False

        malc = st.session_state.malcontento_giocatori.get(gid, 0)
        righe_disp.append(
            {
                "ID": gid,
                "Ruolo": g["Ruolo"],
                "Nome": g["Nome"],
                "OVR": g["OVR"],
                "Stamina": g["Stamina"],
                "Stato": stato_effettivo,
                "Convocabile": "✅ Sì" if convocabile else "❌ No",
                "Malcontento": f"🔥 {malc}" if malc > 0 else "—",
            }
        )

    st.dataframe(pd.DataFrame(righe_disp), use_container_width=True, hide_index=True)

    presidente_membro = next((s for s in staff_membri if s["Ruolo Staff"] == "Presidente"), None)
    st.markdown("#### 🗣️ Intervento del Presidente sui giocatori che non vogliono venire")
    if riluttanti_da_gestire:
        skill_pres = presidente_membro["Skill Staff"] if presidente_membro else 65
        for g in riluttanti_da_gestire:
            col_info, col_act = st.columns([3, 1.4])
            with col_info:
                st.write(
                    f"**#{g['ID']:02d} [{g['Ruolo']}] {g['Nome']}** (OVR {g['OVR']}, Stamina {g['Stamina']}) — "
                    f"Presidente: *{presidente_membro['Nome'] if presidente_membro else 'Dirigenza'}* (Skill {skill_pres})"
                )
            with col_act:
                if st.button("🤝 Fai parlare il Presidente", key=f"pres_talk_{g['ID']}"):
                    rng_p = random.Random(hash((chiave_turno, g["ID"], skill_pres)) & 0xFFFFFFFF)
                    prob_conv = min(0.85, max(0.25, 0.35 + (skill_pres - 65) * 0.015))
                    if rng_p.random() < prob_conv:
                        mappa_disp[g["ID"]]["parlato_presidente"] = "Convinto"
                        st.toast(f"{g['Nome']} convinto dal Presidente: torna disponibile, ma pesa sullo spogliatoio!")
                    else:
                        mappa_disp[g["ID"]]["parlato_presidente"] = "Rifiuta"
                        if g["OVR"] >= 78:
                            st.session_state.malcontento_giocatori[g["ID"]] = (
                                st.session_state.malcontento_giocatori.get(g["ID"], 0) + 1
                            )
                        st.toast(f"{g['Nome']} non viene: il gruppo si compatta, ma perdi un giocatore che può chiedere cessione.")
                    st.rerun()
    else:
        st.caption("Nessun giocatore riluttante in attesa dell'intervento del Presidente per questo turno.")

    st.markdown("---")

    # 3. CONVOCAZIONE FINALE DA 14 ELEMENTI (GIOCATORI + STAFF)
    st.markdown("### 🎯 Lista Gara (Massimo 14 elementi tra Giocatori e Staff)")
    st.caption("Puoi convocare fino a 14 elementi in totale combinando giocatori disponibili/convinti e membri dello staff.")

    giocatori_convocabili = [
        g
        for g in rosa
        if mappa_disp[g["ID"]]["stato"] == "Disponibile"
        or (mappa_disp[g["ID"]]["stato"] == "Non vuole venire" and mappa_disp[g["ID"]]["parlato_presidente"] == "Convinto")
    ]

    opzioni_gioc = {
        f"[GIOC] #{g['ID']:02d} [{g['Ruolo']}] {g['Nome']} — OVR {g['OVR']} · Stam {g['Stamina']}": f"gioc_{g['ID']}"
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

    if bm["note"]:
        for n_txt in bm["note"]:
            st.caption(f"• {n_txt}")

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
