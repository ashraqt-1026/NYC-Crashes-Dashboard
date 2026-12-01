"""Page styling and small layout pieces (cards, insight boxes)."""
import streamlit as st

from . import config

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"], .stMarkdown, p, li {{ font-family: 'Inter', 'Segoe UI', Arial, sans-serif; }}
.stApp {{ background: {config.BG}; color: {config.TEXT}; }}
.block-container {{ padding-top: 2.2rem; max-width: 1250px; }}

h1, h2, h3, h4 {{ font-family: 'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif !important; letter-spacing: .02em;
                   color: {config.TEXT}; font-weight: 600; }}
h2 {{ color: {config.AMBER_LIGHT}; text-transform: uppercase; font-size: 1.5rem !important; margin-top: 1.4rem; }}
h3 {{ font-size: 1.15rem !important; }}

/* sidebar */
[data-testid="stSidebar"] {{ background: #0b0d10; border-right: 1px solid {config.GRID}; }}
[data-testid="stSidebar"] h1 {{ color: {config.AMBER_LIGHT}; font-size: 1.7rem; margin-bottom: 0; }}

/* charts sit on a raised surface */
div[data-testid="stPlotlyChart"] {{ background: {config.CARD}; border: 1px solid {config.GRID};
                                    border-radius: 10px; padding: 6px; }}

/* hero banner with a dashed lane marking underneath */
.hero {{ padding: 6px 0 14px 0; margin-bottom: 18px;
         border-bottom: 3px dashed {config.AMBER}; }}
.hero .kicker {{ font-family: 'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif; color: {config.MUTED}; text-transform: uppercase;
                 letter-spacing: .18em; font-size: .85rem; }}
.hero .title {{ font-family: 'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif; font-weight: 700; font-size: 2.6rem; line-height: 1.05;
                color: {config.TEXT}; }}
.hero .sub {{ color: {config.MUTED}; font-size: 1rem; margin-top: 4px; }}

/* KPI cards */
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 6px 0 14px 0; }}
.kpi {{ background: {config.CARD}; border: 1px solid {config.GRID}; border-radius: 10px; padding: 14px 16px;
        border-left: 4px solid {config.AMBER}; }}
.kpi.red {{ border-left-color: {config.RED}; }}
.kpi .label {{ color: {config.MUTED}; font-size: .78rem; text-transform: uppercase; letter-spacing: .08em; }}
.kpi .value {{ font-family: 'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif; font-size: 2.2rem; font-weight: 700; color: {config.TEXT}; line-height: 1.1; }}
.kpi .note {{ color: {config.MUTED}; font-size: .8rem; }}

/* the "what the data says" box looks like a road sign */
.insights {{ background: {config.CARD}; border: 1px solid {config.GRID}; border-top: 4px solid {config.AMBER_LIGHT};
             border-radius: 10px; padding: 14px 18px 8px 18px; margin: 8px 0 18px 0; }}
.insights .head {{ font-family: 'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif; color: {config.AMBER_LIGHT}; text-transform: uppercase;
                   letter-spacing: .14em; font-size: .9rem; margin-bottom: 6px; }}
.insights ul {{ margin: 0; padding-left: 1.1rem; }}
.insights li {{ margin-bottom: 8px; line-height: 1.45; }}
.insights b {{ color: {config.AMBER_LIGHT}; font-weight: 600; }}

.note {{ color: {config.MUTED}; font-size: .86rem; margin: 4px 0 14px 0; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(kicker, title, subtitle):
    st.markdown(f'<div class="hero"><div class="kicker">{kicker}</div>'
                f'<div class="title">{title}</div><div class="sub">{subtitle}</div></div>',
                unsafe_allow_html=True)


def kpis(items):
    """items: list of (label, value, note, tone) where tone is '' or 'red'."""
    cards = "".join(f'<div class="kpi {tone}"><div class="label">{label}</div>'
                    f'<div class="value">{value}</div><div class="note">{note}</div></div>'
                    for label, value, note, tone in items)
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def insights(lines, head="What the data says"):
    if not lines:
        return
    items = "".join(f"<li>{line}</li>" for line in lines)
    st.markdown(f'<div class="insights"><div class="head">{head}</div><ul>{items}</ul></div>',
                unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)


def small_sample_warning(df, minimum=200):
    if len(df) < minimum:
        st.warning(f"Only {len(df):,} crashes match the filters. Patterns on this page may be noise.")
