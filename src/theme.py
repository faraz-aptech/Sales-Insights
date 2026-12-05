"""Visual theme and small HTML building blocks for the Streamlit UI."""

from __future__ import annotations

import streamlit as st

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', 'Segoe UI', Helvetica, Arial, sans-serif;
}

.stApp {
    background:
        radial-gradient(1200px 600px at 8% -12%, rgba(194, 65, 12, 0.08), transparent 60%),
        radial-gradient(1000px 520px at 100% 0%, rgba(15, 118, 110, 0.07), transparent 55%),
        #FAF7F2;
}

.block-container {
    max-width: 1480px;
    padding-top: 1.3rem;
    padding-bottom: 2.5rem;
}

section[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E7E5E4;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.4rem;
}

.hero {
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: space-between;
    gap: 18px 24px;
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid #E7E5E4;
    border-radius: 20px;
    padding: 26px 28px;
    box-shadow: 0 1px 2px rgba(28, 25, 23, 0.04);
    margin-bottom: 18px;
}

.hero-copy {
    flex: 1 1 360px;
    min-width: 0;
}

.hero-eyebrow {
    color: #C2410C;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.hero h1 {
    color: #1C1917;
    font-size: clamp(1.8rem, 2.4vw, 2.6rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.05;
    margin: 0 0 8px 0;
}

.hero p {
    color: #57534E;
    font-size: 0.95rem;
    line-height: 1.55;
    margin: 0;
    max-width: 760px;
}

.hero-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: flex-start;
    flex: 0 1 auto;
}

.chip {
    background: #FFF7ED;
    border: 1px solid #FED7AA;
    color: #9A3412;
    border-radius: 999px;
    padding: 6px 12px;
    font-size: 0.76rem;
    font-weight: 600;
    white-space: nowrap;
}

.chip.teal {
    background: #F0FDFA;
    border-color: #99F6E4;
    color: #0F766E;
}

.kpi-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
    margin-bottom: 4px;
}

.kpi-card {
    position: relative;
    overflow: hidden;
    background: #FFFFFF;
    border: 1px solid #E7E5E4;
    border-radius: 16px;
    padding: 18px 20px 16px;
    box-shadow: 0 1px 2px rgba(28, 25, 23, 0.04);
    min-height: 128px;
}

.kpi-card::before {
    content: "";
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 4px;
    background: var(--accent, #C2410C);
}

.kpi-label {
    color: #78716C;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.09em;
    text-transform: uppercase;
}

.kpi-value {
    color: #1C1917;
    font-size: clamp(1.4rem, 1.1vw + 0.85rem, 1.8rem);
    font-weight: 800;
    letter-spacing: -0.025em;
    line-height: 1.1;
    margin: 8px 0 6px;
    white-space: nowrap;
}

.kpi-foot {
    color: #78716C;
    font-size: 0.8rem;
    line-height: 1.35;
}

.section-title {
    color: #1C1917;
    font-size: 1.06rem;
    font-weight: 700;
    letter-spacing: -0.01em;
    margin: 2px 0 2px;
}

.section-sub {
    color: #78716C;
    font-size: 0.82rem;
    line-height: 1.45;
    margin-bottom: 6px;
}

.insight {
    background: #FFF7ED;
    border: 1px solid #FED7AA;
    border-radius: 12px;
    padding: 10px 12px;
    color: #7C2D12;
    font-size: 0.86rem;
    line-height: 1.45;
    margin: 8px 0 4px;
}

.insight-tag {
    display: inline-block;
    background: #C2410C;
    color: #FFFFFF;
    border-radius: 999px;
    padding: 1px 8px;
    font-size: 0.62rem;
    font-weight: 800;
    letter-spacing: 0.08em;
    margin-right: 6px;
    vertical-align: 1px;
}

.footer {
    text-align: center;
    color: #A8A29E;
    font-size: 0.76rem;
    line-height: 1.6;
    padding: 26px 0 6px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid #E7E5E4 !important;
    border-radius: 16px;
    box-shadow: 0 1px 2px rgba(28, 25, 23, 0.04);
}

div[data-testid="stVerticalBlockBorderWrapper"] > div {
    padding: 0.35rem 0.55rem;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    border-bottom: 1px solid #E7E5E4;
    margin-bottom: 14px;
}

.stTabs [data-baseweb="tab"] {
    height: 40px;
    border-radius: 10px 10px 0 0;
    padding: 0 16px;
    font-weight: 600;
    color: #78716C;
}

.stTabs [aria-selected="true"] {
    background: #FFF7ED !important;
    color: #C2410C !important;
    border-bottom: 2px solid #C2410C;
}

.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    font-weight: 600;
}

[data-testid="stDataFrame"] {
    border: 1px solid #E7E5E4;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E7E5E4;
    border-radius: 14px;
    padding: 12px 14px;
}

@media (max-width: 900px) {
    div[data-testid="stHorizontalBlock"] {
        flex-wrap: wrap;
    }

    div[data-testid="stColumn"] {
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 100% !important;
    }
}
"""


def inject_css() -> None:
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def hero(title: str, subtitle: str, chips: list[tuple[str, str]]) -> str:
    chip_html = "".join(
        f'<span class="chip {klass}">{text}</span>' for text, klass in chips
    )
    return f"""
    <div class="hero">
        <div class="hero-copy">
            <div class="hero-eyebrow">Restaurant orders · Power BI recreation</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        <div class="hero-meta">{chip_html}</div>
    </div>
    """


def kpi_card(
    label: str, value: str, footnote: str, accent: str = "#C2410C"
) -> str:
    return (
        f'<div class="kpi-card" style="--accent:{accent}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-foot">{footnote}</div>'
        "</div>"
    )


def section_header(title: str, subtitle: str | None = None) -> str:
    html = f'<div class="section-title">{title}</div>'
    if subtitle:
        html += f'<div class="section-sub">{subtitle}</div>'
    return html


def insight(text: str) -> str:
    return f'<div class="insight"><span class="insight-tag">INSIGHT</span>{text}</div>'


def footer(text: str) -> str:
    return f'<div class="footer">{text}</div>'
