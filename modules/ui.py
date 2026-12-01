"""Page styling and small layout pieces (cards, insight boxes)."""
import html

import streamlit as st

from . import config

FONT_BODY = "'Inter', 'Segoe UI', Arial, sans-serif"
FONT_HEAD = "'Barlow Condensed', 'Arial Narrow', 'Helvetica Neue', Arial, sans-serif"

# Card accent colors: the same meaning as the charts
TONES = {"blue": config.CRASH, "orange": config.INJURY, "red": config.FATAL,
         "darkred": config.FATAL_DARK, "gray": config.NEUTRAL}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Inter:wght@400;500;600&display=swap');

html, body, [class*="css"], .stMarkdown, p, li {{ font-family: {FONT_BODY}; }}
.stApp {{ background: {config.BG}; color: {config.TEXT}; }}
.block-container {{ padding-top: 3.4rem; max-width: 1300px; }}

h1, h2, h3, h4 {{ font-family: {FONT_HEAD} !important; letter-spacing: .02em; color: {config.TEXT}; font-weight: 600; }}
h2 {{ text-transform: uppercase; font-size: 1.45rem !important; margin-top: 1.4rem; color: #CBD5E1; }}
h3 {{ font-size: 1.15rem !important; }}

/* sidebar: always dark, navigation first, filters second */
[data-testid="stSidebar"] {{ background: #0b121a; border-right: 1px solid #1f2d3d; }}
.brand {{ font-family: {FONT_HEAD}; font-weight: 700; font-size: 2rem; letter-spacing: .08em; color: {config.TEXT}; line-height: 1; }}
.brand-tag {{ color: {config.MUTED}; font-size: .78rem; margin: 4px 0 10px 0; }}
.side-label {{ font-family: {FONT_HEAD}; color: {config.MUTED}; text-transform: uppercase; letter-spacing: .16em;
               font-size: .8rem; margin: 6px 0 2px 0; }}
.side-count {{ color: {config.MUTED}; font-size: .82rem; margin-top: 4px; }}

/* every card: soft gradient, thin border, same radius */
div[data-testid="stPlotlyChart"], .card {{ background: linear-gradient(160deg, #1F2E40 0%, {config.CARD} 70%);
    border: 1px solid rgba(148, 163, 184, .16); border-radius: 12px; padding: 6px; }}
.card {{ padding: 14px 16px; }}

/* top bar: breadcrumb on the left, status pill on the right */
.topbar {{ display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; margin-bottom: 6px; }}
.crumb {{ color: {config.MUTED}; font-size: .82rem; letter-spacing: .04em; }}
.crumb b {{ color: {config.TEXT}; font-weight: 500; }}
.pill {{ background: rgba(56, 189, 248, .10); border: 1px solid rgba(56, 189, 248, .35); color: {config.CRASH};
         border-radius: 999px; padding: 3px 12px; font-size: .78rem; white-space: nowrap; }}
.pill .dot {{ display: inline-block; width: 7px; height: 7px; border-radius: 50%; background: {config.LOWER}; margin-right: 7px; }}

/* page header */
.hero {{ padding: 2px 0 12px 0; margin-bottom: 16px; border-bottom: 1px solid rgba(148, 163, 184, .18); }}
.hero .title {{ font-family: {FONT_HEAD}; font-weight: 700; font-size: 2.4rem; line-height: 1.05; color: {config.TEXT}; }}
.hero .sub {{ color: {config.MUTED}; font-size: .95rem; margin-top: 4px; }}

/* section label above a group of cards */
.section {{ font-family: {FONT_HEAD}; color: {config.MUTED}; text-transform: uppercase; letter-spacing: .16em;
            font-size: .85rem; margin: 18px 0 8px 0; }}

/* KPI cards: icon chip, number, change against the previous week */
.kpis {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin: 6px 0 14px 0; }}
.kpi {{ background: linear-gradient(160deg, #1F2E40 0%, {config.CARD} 70%); border: 1px solid rgba(148, 163, 184, .16);
        border-radius: 12px; padding: 14px 16px; position: relative; }}
.kpi .label {{ color: {config.MUTED}; font-size: .74rem; text-transform: uppercase; letter-spacing: .08em; padding-right: 40px; }}
.kpi .value {{ font-family: {FONT_HEAD}; font-size: 2.3rem; font-weight: 700; line-height: 1.15; color: {config.TEXT}; }}
.kpi .note {{ color: {config.MUTED}; font-size: .8rem; }}
.kpi .delta {{ font-size: .78rem; margin-top: 2px; }}
.kpi .delta.up {{ color: {config.WARN}; }}
.kpi .delta.down {{ color: {config.LOWER}; }}
.kpi .chip {{ position: absolute; top: 12px; right: 12px; width: 32px; height: 32px; border-radius: 9px;
              display: flex; align-items: center; justify-content: center; background: rgba(148, 163, 184, .12); }}
.kpi .chip svg {{ width: 17px; height: 17px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }}
{"".join(f".kpi.{name} .chip {{ color: {color}; background: {color}22; }} .kpi.{name} .value {{ color: {color}; }}" for name, color in TONES.items())}
{"".join(f".kpi.{name} {{ border-top: 2px solid {color}; }}" for name, color in TONES.items())}

/* hot spot panel beside the map */
.panel {{ overflow-y: auto; padding: 12px 14px; }}
.panel .head {{ font-family: {FONT_HEAD}; text-transform: uppercase; letter-spacing: .14em; color: {config.MUTED}; font-size: .9rem; }}
.panel .sub {{ color: {config.MUTED}; font-size: .76rem; margin-bottom: 8px; }}
.spot {{ border-top: 1px solid rgba(148, 163, 184, .14); padding: 9px 0; }}
.spot .row {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
.spot .name {{ font-size: .9rem; font-weight: 500; color: {config.TEXT}; }}
.spot .rank {{ color: {config.MUTED}; margin-right: 6px; font-size: .8rem; }}
.badge {{ font-size: .68rem; padding: 1px 8px; border-radius: 999px; white-space: nowrap; }}
.badge.fatal {{ color: {config.FATAL}; background: {config.FATAL}22; }}
.badge.injury {{ color: {config.INJURY}; background: {config.INJURY}22; }}
.badge.crash {{ color: {config.CRASH}; background: {config.CRASH}22; }}
.bar {{ height: 5px; background: rgba(148, 163, 184, .16); border-radius: 3px; margin: 6px 0 4px 0; }}
.bar i {{ display: block; height: 5px; border-radius: 3px; }}
.spot .stats {{ color: {config.MUTED}; font-size: .76rem; }}

/* "what the data says": key numbers use the same colors as the charts */
.insights {{ background: {config.CARD}; border-radius: 10px; border-top: 3px solid {config.CRASH};
             padding: 14px 18px 8px 18px; margin: 8px 0 18px 0; }}
.insights .head {{ font-family: {FONT_HEAD}; color: {config.MUTED}; text-transform: uppercase; letter-spacing: .14em;
                   font-size: .9rem; margin-bottom: 6px; }}
.insights ul {{ margin: 0; padding-left: 1.1rem; }}
.insights li {{ margin-bottom: 8px; line-height: 1.5; }}
.insights b {{ color: {config.TEXT}; font-weight: 600; }}
.insights b.blue {{ color: {config.CRASH}; }}
.insights b.orange {{ color: {config.INJURY}; }}
.insights b.red {{ color: {config.FATAL}; }}
.insights b.green {{ color: {config.LOWER}; }}
.insights b.yellow {{ color: {config.WARN}; }}

/* notes under charts; cautions (small counts, missing data) are yellow */
.note {{ color: {config.MUTED}; font-size: .86rem; margin: 4px 0 14px 0; }}
.note.warn {{ border-left: 3px solid {config.WARN}; padding-left: 10px; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def brand():
    st.sidebar.markdown('<div class="brand">NYC CRASHES</div>'
                        '<div class="brand-tag">Understanding road safety through data</div>',
                        unsafe_allow_html=True)


def side_label(text, container=None):
    (container or st.sidebar).markdown(f'<div class="side-label">{text}</div>', unsafe_allow_html=True)


def hero(kicker, title, subtitle, pill=None):
    """Breadcrumb top bar, page title and a one-line description. pill is optional status text on the right."""
    page = kicker.split("·")[0].strip().rstrip("?")
    status = f'<div class="pill"><span class="dot"></span>{pill}</div>' if pill else ""
    st.markdown(f'<div class="hero"><div class="topbar"><div class="crumb">NYC Crashes &rsaquo; <b>{page}</b></div>{status}</div>'
                f'<div class="title">{title}</div><div class="sub">{subtitle}</div></div>',
                unsafe_allow_html=True)


def section(text):
    st.markdown(f'<div class="section">{text}</div>', unsafe_allow_html=True)


# Small line icons (24x24 grid) for the KPI chips
ICONS = {
    "pulse": '<polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/>',
    "person": '<path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    "alert": '<path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>'
             '<line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
    "cross": '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>',
    "flag": '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/>',
}


def kpi_cards(items):
    """items: list of (label, value, note, tone, icon, delta).
    delta is None or (text, direction) with direction 'up' (more of a bad thing, yellow) or 'down' (less, green)."""
    cards = ""
    for label, value, note_text, tone, icon, delta in items:
        arrow = {"up": "&#9650;", "down": "&#9660;"}
        change = f'<div class="delta {delta[1]}">{arrow[delta[1]]} {delta[0]}</div>' if delta else ""
        cards += (f'<div class="kpi {tone}"><div class="chip"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg></div>'
                  f'<div class="label">{label}</div><div class="value">{value}</div>'
                  f'<div class="note">{note_text}</div>{change}</div>')
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def hotspot_panel(spots, metric, height=560):
    """Scrollable ranked list. spots: table with street, crashes, injured, killed (already sorted)."""
    colors = {"crashes": config.CRASH, "injured": config.INJURY, "killed": config.FATAL}
    top = max(spots[metric].max(), 1)
    rows = ""
    for rank, r in enumerate(spots.itertuples(index=False), start=1):
        if r.killed > 0:
            badge = '<span class="badge fatal">Fatal</span>'
        elif r.injured > 0:
            badge = '<span class="badge injury">Injury</span>'
        else:
            badge = '<span class="badge crash">Crash</span>'
        width = getattr(r, metric) / top * 100
        rows += (f'<div class="spot"><div class="row"><div class="name"><span class="rank">{rank}</span>{html.escape(str(r.street))}</div>{badge}</div>'
                 f'<div class="bar"><i style="width:{width:.0f}%; background:{colors[metric]}"></i></div>'
                 f'<div class="stats">{int(r.crashes):,} crashes &middot; {int(r.injured):,} injured &middot; {int(r.killed):,} killed</div></div>')
    st.markdown(f'<div class="card panel" style="height:{height}px"><div class="head">Top hot spots</div>'
                f'<div class="sub">Streets ranked by the measure you picked</div>{rows}</div>',
                unsafe_allow_html=True)


def kpis(items):
    """items: list of (label, value, note, tone); tone is blue, orange, red, darkred, gray or ''."""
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


def note(text, warn=False):
    css = "note warn" if warn else "note"
    st.markdown(f'<div class="{css}">{text}</div>', unsafe_allow_html=True)


def small_sample_warning(df, minimum=200):
    if len(df) < minimum:
        st.warning(f"Only {len(df):,} crashes match the filters. Patterns on this page may be noise.")