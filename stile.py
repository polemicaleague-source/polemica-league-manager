import streamlit as st

FORMAZIONI_CAMPO_A_7 = {
    "3-2-1": [("ATT", "Punta"), ("CC", "Mezzala Sx"), ("CC", "Mezzala Dx"), ("DIF", "Braccetto Sx"), ("DIF", "Centrale"), ("DIF", "Braccetto Dx"), ("POR", "Portiere")],
    "2-3-1": [("ATT", "Punta"), ("CC", "Esterno Sx"), ("CC", "Regista"), ("CC", "Esterno Dx"), ("DIF", "Difensore Sx"), ("DIF", "Difensore Dx"), ("POR", "Portiere")],
    "3-1-2": [("ATT", "Punta Sx"), ("ATT", "Punta Dx"), ("CC", "Trequartista/Mediano"), ("DIF", "Braccetto Sx"), ("DIF", "Centrale"), ("DIF", "Braccetto Dx"), ("POR", "Portiere")],
    "2-2-2": [("ATT", "Punta Sx"), ("ATT", "Punta Dx"), ("CC", "Centrocampista Sx"), ("CC", "Centrocampista Dx"), ("DIF", "Difensore Sx"), ("DIF", "Difensore Dx"), ("POR", "Portiere")],
    "1-2-3": [("ATT", "Ala Sx"), ("ATT", "Punta"), ("ATT", "Ala Dx"), ("CC", "Mezzala Sx"), ("CC", "Mezzala Dx"), ("DIF", "Libero/Centrale"), ("POR", "Portiere")],
    "4-1-1": [("ATT", "Punta"), ("CC", "Centrocampista"), ("DIF", "Terzino Sx"), ("DIF", "Centrale Sx"), ("DIF", "Centrale Dx"), ("DIF", "Terzino Dx"), ("POR", "Portiere")],
}


def applica_stile_calcistico():
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&family=Inter:wght@400;500;600;700&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', sans-serif;
            }
            .main .block-container {
                max-width: 1120px;
                padding-top: 1.6rem;
                padding-bottom: 3rem;
            }
            .stadium-hero {
                background:
                    radial-gradient(circle at 88% 20%, rgba(163, 230, 53, 0.18) 0%, transparent 45%),
                    repeating-linear-gradient(
                        90deg,
                        #0b2e1e 0px,
                        #0b2e1e 48px,
                        #0e3825 48px,
                        #0e3825 96px
                    );
                color: #f8fafc;
                padding: 1.65rem 1.9rem;
                border-radius: 16px;
                border: 2px solid #1e563c;
                box-shadow: 0 10px 25px rgba(6, 24, 16, 0.22);
                margin-bottom: 1.2rem;
            }
            .stadium-kicker {
                font-family: 'Oswald', sans-serif;
                text-transform: uppercase;
                letter-spacing: 0.12em;
                font-size: 0.78rem;
                color: #a3e635;
                margin-bottom: 0.25rem;
            }
            .stadium-title {
                font-family: 'Oswald', sans-serif;
                font-size: 2.05rem;
                font-weight: 700;
                letter-spacing: 0.02em;
                text-transform: uppercase;
                margin: 0 0 0.35rem 0;
                color: #ffffff;
            }
            .stadium-sub {
                color: #d1fae5;
                font-size: 0.95rem;
                margin: 0;
            }
            .step-badge {
                display: inline-block;
                background: #14532d;
                color: #dcfce7;
                border: 1px solid #22c55e;
                font-family: 'Oswald', sans-serif;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                font-weight: 600;
                font-size: 0.8rem;
                padding: 0.22rem 0.75rem;
                border-radius: 999px;
                margin-bottom: 0.55rem;
            }
            .legend-box {
                background: linear-gradient(180deg, #f0fdf4 0%, #f8fafc 100%);
                border: 1px solid #bbf7d0;
                border-left: 5px solid #16a34a;
                border-radius: 10px;
                padding: 0.95rem 1.2rem;
                margin-bottom: 1.15rem;
                font-size: 0.93rem;
                color: #1e293b;
            }
            .tactic-card {
                background: linear-gradient(135deg, #ffffff 0%, #f0fdf4 100%);
                border: 1px solid #86efac;
                border-left: 6px solid #15803d;
                border-radius: 12px;
                padding: 0.8rem 1.05rem;
                margin-top: 0.4rem;
                margin-bottom: 1rem;
                box-shadow: 0 2px 8px rgba(21, 128, 61, 0.07);
            }
            .tactic-card-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 0.25rem;
            }
            .tactic-card-title {
                font-family: 'Oswald', sans-serif;
                font-size: 1.05rem;
                font-weight: 600;
                letter-spacing: 0.02em;
                color: #14532d;
                text-transform: uppercase;
            }
            .tactic-card-tag {
                background: #dcfce7;
                color: #166534;
                font-size: 0.75rem;
                font-weight: 600;
                padding: 0.15rem 0.55rem;
                border-radius: 999px;
                border: 1px solid #86efac;
            }
            .club-card {
                background: #ffffff;
                border: 1px solid #cbd5e1;
                border-top: 4px solid #15803d;
                border-radius: 12px;
                padding: 0.95rem 1.15rem;
                margin-bottom: 0.9rem;
                box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
            }
            .club-role-label {
                font-family: 'Oswald', sans-serif;
                text-transform: uppercase;
                letter-spacing: 0.06em;
                font-size: 0.76rem;
                color: #15803d;
                margin-bottom: 0.2rem;
            }
            .pitch-board {
                background: repeating-linear-gradient(
                    0deg,
                    #15803d 0px,
                    #15803d 36px,
                    #166534 36px,
                    #166534 72px
                );
                border: 3px solid rgba(255, 255, 255, 0.85);
                border-radius: 14px;
                padding: 1.1rem;
                color: #ffffff;
                margin-bottom: 1rem;
            }
            .pitch-chip {
                display: inline-block;
                background: rgba(15, 23, 42, 0.82);
                border: 1px solid #a3e635;
                color: #f8fafc;
                border-radius: 8px;
                padding: 0.3rem 0.65rem;
                margin: 0.2rem;
                font-size: 0.82rem;
                font-weight: 600;
            }
            div[data-testid="stMetric"] {
                background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
                border: 1px solid #334155;
                padding: 0.8rem 1rem;
                border-radius: 12px;
            }
            div[data-testid="stMetric"] label {
                color: #94a3b8 !important;
                font-weight: 600 !important;
            }
            div[data-testid="stMetric"] [data-testid="stMetricValue"] {
                font-family: 'Oswald', sans-serif !important;
                color: #a3e635 !important;
                font-size: 1.7rem !important;
            }
            div.stButton > button[kind="primary"] {
                background-color: #15803d;
                border-color: #15803d;
                color: #ffffff;
                font-weight: 600;
                border-radius: 10px;
                padding: 0.5rem 1.2rem;
            }
            div.stButton > button[kind="primary"]:hover {
                background-color: #166534;
                border-color: #166534;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def mostra_banner_stadio():
    st.markdown(
        """
        <div class="stadium-hero">
            <div class="stadium-kicker">Polemica League · Matchday & Run Setup</div>
            <div class="stadium-title">⚽ Polemica League Manager</div>
            <p class="stadium-sub">Questionario di inizio RUN: imposta identità, modulo, mazzo tattico, rosa e dirigenza della tua squadra.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def mostra_carta_generata(carta):
    st.markdown(
        f'<div class="tactic-card">'
        f'<div class="tactic-card-header">'
        f'<span class="tactic-card-title">🃏 {carta["Nome Carta"]}</span>'
        f'<span class="tactic-card-tag">{carta["Famiglia"]} · {carta["Momento"]}</span>'
        f'</div>'
        f'<div>{carta["Effetto"]} · <span style="color:#475569;">Costo stamina: {carta["Costo Stam"]:.2f}</span></div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def mostra_stato_in_fondo(titolo, stats, carte):
    st.markdown("---")
    st.markdown(f"#### 📊 {titolo}")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("ATT · Spinta Offensiva", f"{stats['att']:+.1f}")
    m2.metric("DIF · Tenuta Difensiva", f"{stats['dif']:+.1f}")
    m3.metric("Consumo / Azione", f"{stats['consumo']:+.2f}")
    m4.metric("Ordine · Lucidità & Cambi", f"{stats['ordine']:+.1f}")
    st.caption(f"Carte nel mazzo accumulate finora: {len(carte)} ({', '.join(c['Nome Carta'] for c in carte)})")


def mostra_lavagna_modulo(schieramento):
    pedine = FORMAZIONI_CAMPO_A_7.get(schieramento, FORMAZIONI_CAMPO_A_7["3-2-1"])
    chips = "".join(f'<span class="pitch-chip">[{ruolo}] {zona}</span>' for ruolo, zona in pedine)
    st.markdown(
        f'<div class="pitch-board">'
        f'<div style="font-family:Oswald,sans-serif;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">'
        f'🏟️ Lavagna Campo a 7 — Modulo {schieramento}</div>'
        f'<div>{chips}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
