import random
import pandas as pd
import streamlit as st

NOMI_RIVALI = [
    "Team of Friends", "72021", "Eden Milan", "Super In Eleven", "Roseè FC",
    "Vecchia Oria", "Dream Team", "Paradise", "Eternals", "Connicolasivola",
    "Eukseinos", "F.C. Imperiali", "FMC Sud", "GM Emabet", "New Team",
    "F.C. Li Castelli", "Paris Saint Vurtagghie", "Ri.Co.Gas.", "Club Santos Miseria",
    "San Paolo", "Senza Padroni", "Sulcloud Team", "The Old Lady", "Life Core",
    "La 167", "Luppolese", "Maracana", "Fighters", "Divano Kiev", "K Maron",
    "Freedrinkz", "Saint Cosmo", "Atletico al Bar", "Real Benevengo", "L.A. Chievo",
    "Atletico Manontroppo", "Adp Fiffa Inda Street", "Francavilla Posse", "Ballers",
    "Triplosette", "Joga Bonito", "FC Pirates", "Longobarda", "Delfini Messapici",
    "Stratton Oakmont", "Beverly Inps", "CBCR", "Fc Vikings", "Marines",
    "Bitter", "Il Pallino"
]

FORMULE_TORNEO = [
    "Coppa a eliminazione diretta",
    "Campionato",
    "Campionato + Playoff finali",
]

STILI_RIVALI = [
    ("3-2-1", "Equilibrata", 0.0, 1.0, 1.5),
    ("2-3-1", "Palleggio", 2.0, -1.0, 1.5),
    ("3-1-2", "Offensiva", 2.5, 0.5, -1.0),
    ("2-2-2", "Speculare", 2.0, 1.0, -0.5),
    ("1-2-3", "Ultra-Offensiva", 4.0, -3.5, -2.0),
    ("4-1-1", "Difensiva", -2.5, 3.5, 2.0),
]


def descrivi_struttura_torneo(formula, n_squadre):
    if formula == "Coppa a eliminazione diretta":
        if n_squadre == 8:
            return "Tabellone a 8 squadre: Quarti di finale -> Semifinali -> Finale (3 turni)."
        if n_squadre == 16:
            return "Tabellone a 16 squadre: Ottavi di finale -> Quarti -> Semifinali -> Finale (4 turni)."
        turni_preliminari = n_squadre - 8
        return (
            f"Tabellone a {n_squadre} squadre: Turno preliminare ({turni_preliminari} sfide per ridurre a 8) "
            f"-> Quarti -> Semifinali -> Finale."
        )

    giornate = n_squadre - 1
    if formula == "Campionato":
        return f"Girone all'italiana di sola andata a {n_squadre} squadre: {giornate} giornate (1 partita contro ogni rivale), vince la 1ª in classifica."

    if n_squadre <= 7:
        qualificate = 4
        fasi_po = "Semifinali e Finale"
    else:
        qualificate = 8
        fasi_po = "Quarti di finale, Semifinali e Finale"
    nota_tutte = " (passano tutte al tabellone finale)" if qualificate == n_squadre else ""
    return (
        f"Girone di sola andata a {n_squadre} squadre ({giornate} giornate) + Playoff finali: "
        f"si qualificano le prime {qualificate}{nota_tutte} per disputare {fasi_po}."
    )


def _profilo_rivale_da_nome(nome, rng):
    modulo, profilo, b_att, b_dif, b_ord = rng.choice(STILI_RIVALI)
    forza_base = rng.randint(71, 83)
    att_riv = round(b_att + rng.uniform(-0.5, 0.8), 1)
    dif_riv = round(b_dif + rng.uniform(-0.5, 0.8), 1)
    ord_riv = round(b_ord + rng.uniform(-0.5, 0.5), 1)
    return {
        "Squadra": nome,
        "Modulo": modulo,
        "Stile": profilo,
        "Forza Rosa": forza_base,
        "ATT": f"{att_riv:+.1f}",
        "DIF": f"{dif_riv:+.1f}",
        "Ordine": f"{ord_riv:+.1f}",
    }


@st.cache_data
def genera_rivali_automatici(n_rivali, nome_squadra_utente="", seed=2026):
    rng = random.Random(seed)
    pool_nomi = [n for n in NOMI_RIVALI if n.strip().lower() != nome_squadra_utente.strip().lower()]
    rng.shuffle(pool_nomi)
    scelte = pool_nomi[:n_rivali]
    rivali = [_profilo_rivale_da_nome(nome, rng) for nome in scelte]
    return sorted(rivali, key=lambda r: (-r["Forza Rosa"], r["Squadra"]))


def costruisci_rivali_manuali(nomi_selezionati, n_rivali, nome_squadra_utente="", seed=2026, auto_completa=True):
    rng = random.Random(seed + 500)
    disponibili = [n for n in NOMI_RIVALI if n.strip().lower() != nome_squadra_utente.strip().lower()]
    validi = [n for n in nomi_selezionati if n in disponibili][:n_rivali]

    if auto_completa and len(validi) < n_rivali:
        rimasti = [n for n in disponibili if n not in validi]
        rng.shuffle(rimasti)
        validi.extend(rimasti[: n_rivali - len(validi)])

    rivali = [_profilo_rivale_da_nome(nome, rng) for nome in validi]
    return sorted(rivali, key=lambda r: (-r["Forza Rosa"], r["Squadra"]))


def ottieni_rivali_configurati(d_tor, nome_squadra_utente):
    n_rivali = int(d_tor["n_squadre"]) - 1
    if d_tor.get("modalita_rivali") == "Scelta manuale":
        return costruisci_rivali_manuali(
            nomi_selezionati=d_tor.get("rivali_manuali", []),
            n_rivali=n_rivali,
            nome_squadra_utente=nome_squadra_utente,
            seed=int(d_tor.get("seed_rivali", 2026)),
            auto_completa=bool(d_tor.get("auto_completa_rivali", True)),
        )
    return genera_rivali_automatici(
        n_rivali=n_rivali,
        nome_squadra_utente=nome_squadra_utente,
        seed=int(d_tor.get("seed_rivali", 2026)),
    )


def render_step_torneo(vai_a_step):
    st.markdown('<span class="step-badge">Setting del Torneo</span>', unsafe_allow_html=True)
    st.subheader("Configura il torneo e le squadre rivali")

    d_sr = st.session_state.data_squadra_rosa
    d_tor = st.session_state.data_torneo

    c1, c2 = st.columns([2, 2])
    with c1:
        nome_torneo = st.text_input("Nome del torneo", value=d_tor["nome_torneo"])
    with c2:
        formula = st.selectbox(
            "Formula del torneo",
            FORMULE_TORNEO,
            index=FORMULE_TORNEO.index(d_tor["formula"]),
        )

    if formula == "Coppa a eliminazione diretta":
        opzioni_num = list(range(8, 17))
        default_num = d_tor["n_squadre"] if d_tor["n_squadre"] in opzioni_num else 8
        n_squadre = st.select_slider(
            "Numero di squadre partecipanti (Coppa: min 8 — max 16)",
            options=opzioni_num,
            value=default_num,
        )
    else:
        opzioni_num = list(range(6, 11))
        default_num = d_tor["n_squadre"] if d_tor["n_squadre"] in opzioni_num else 8
        n_squadre = st.select_slider(
            "Numero di squadre partecipanti (Campionato: min 6 — max 10)",
            options=opzioni_num,
            value=default_num,
        )

    st.info(f"**Struttura torneo:** {descrivi_struttura_torneo(formula, n_squadre)}")

    n_rivali = n_squadre - 1
    modalita_opts = ["Scelta automatica", "Scelta manuale"]
    modalita_corrente = d_tor.get("modalita_rivali", "Scelta automatica")
    modalita_rivali = st.radio(
        "Come vuoi definire le squadre rivali?",
        modalita_opts,
        index=modalita_opts.index(modalita_corrente) if modalita_corrente in modalita_opts else 0,
        horizontal=True,
    )

    pool_disponibile = [
        n for n in NOMI_RIVALI if n.strip().lower() != d_sr["nome_squadra"].strip().lower()
    ]
    rivali_manuali = list(d_tor.get("rivali_manuali", []))[:n_rivali]
    auto_completa_rivali = bool(d_tor.get("auto_completa_rivali", True))

    if modalita_rivali == "Scelta automatica":
        c_tit, c_btn = st.columns([3, 1])
        with c_tit:
            st.markdown(f"#### Rivali sorteggiate automaticamente ({n_rivali} rivali + **{d_sr['nome_squadra']}**)")
        with c_btn:
            if st.button("🎲 Sorteggia di nuovo"):
                st.session_state.data_torneo["seed_rivali"] = int(d_tor["seed_rivali"]) + 1
                st.rerun()

        rivali = genera_rivali_automatici(
            n_rivali=n_rivali,
            nome_squadra_utente=d_sr["nome_squadra"],
            seed=int(st.session_state.data_torneo["seed_rivali"]),
        )
    else:
        st.markdown(f"#### Scegli fino a {n_rivali} squadre rivali")
        auto_completa_rivali = st.checkbox(
            "Completa in automatico i posti mancanti con rivali casuali",
            value=auto_completa_rivali,
        )
        default_manuali = [n for n in rivali_manuali if n in pool_disponibile][:n_rivali]
        rivali_manuali = st.multiselect(
            f"Seleziona le rivali (massimo {n_rivali})",
            options=pool_disponibile,
            default=default_manuali,
            max_selections=n_rivali,
        )
        rivali = costruisci_rivali_manuali(
            nomi_selezionati=rivali_manuali,
            n_rivali=n_rivali,
            nome_squadra_utente=d_sr["nome_squadra"],
            seed=int(st.session_state.data_torneo["seed_rivali"]),
            auto_completa=auto_completa_rivali,
        )

    if rivali:
        df_rivali = pd.DataFrame(rivali)[["Squadra", "Modulo", "Stile", "Forza Rosa", "ATT", "DIF", "Ordine"]]
        st.dataframe(df_rivali, use_container_width=True, hide_index=True)
    else:
        st.warning("Seleziona almeno una rivale oppure attiva il completamento automatico.")

    st.markdown("")
    col_back, col_next = st.columns([1, 3])
    with col_back:
        if st.button("← Torna al Riepilogo Squadra"):
            vai_a_step(4)
    with col_next:
        if st.button("Conferma Torneo e vai al Riepilogo Finale →", type="primary"):
            st.session_state.data_torneo = {
                "nome_torneo": nome_torneo.strip() or "Polemica League",
                "formula": formula,
                "n_squadre": int(n_squadre),
                "modalita_rivali": modalita_rivali,
                "rivali_manuali": rivali_manuali,
                "auto_completa_rivali": auto_completa_rivali,
                "seed_rivali": int(st.session_state.data_torneo["seed_rivali"]),
            }
            vai_a_step(6)
