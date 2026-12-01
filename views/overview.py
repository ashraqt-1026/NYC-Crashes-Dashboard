"""Page 1: the whole picture, laid out like a control room: KPIs, map with hot spots, small trends."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from modules import charts, config, insights, metrics, ui

RANK_BY = {"Crashes": "crashes", "People injured": "injured", "People killed": "killed"}


def change(now, before, kind):
    """Change against the previous 7 days. kind 'pct' gives a percentage, 'abs' gives a count (for rare events)."""
    if kind == "pct":
        if before == 0:
            return None
        diff = (now - before) / before * 100
        text = f"{abs(diff):.0f}% vs previous 7 days"
    else:
        diff = now - before
        text = f"{abs(diff):.0f} vs previous 7 days"
    if round(diff) == 0:
        return None
    return (text, "up" if diff > 0 else "down")


def week_totals(df, end):
    """Totals for the last 7 days and the 7 days before them."""
    day = df["date"].dt.normalize()
    end = pd.Timestamp(end)
    last = df[day > end - pd.Timedelta(days=7)]
    before = df[(day > end - pd.Timedelta(days=14)) & (day <= end - pd.Timedelta(days=7))]
    return last, before


def mini_trend(x, y, title, big, color, kind="line"):
    """A small card: title, one big number, and the trend underneath."""
    fig = go.Figure()
    if kind == "bar":
        fig.add_bar(x=x, y=y, marker_color=color)
    else:
        fig.add_scatter(x=x, y=y, mode="lines", line=dict(color=color, width=2), fill="tozeroy",
                        fillcolor=color + "22")
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(showgrid=False, showticklabels=False, rangemode="tozero")
    fig = charts.style(fig, 210, title)
    fig.update_layout(margin=dict(l=10, r=10, t=50, b=10),
                      title=dict(text=f"{title}  <b style='color:{color}'>{big}</b>"))
    return fig


def show(df, start, end):
    year = df["date"].dt.year.mode().iat[0] if len(df) else ""
    pill = f"{start:%d %b} to {end:%d %b %Y} &middot; {len(df):,} crashes" if len(df) else None
    ui.hero(f"Overview · {year} · police-reported crashes", "Crashes on the Road",
            "A crash is in this data when someone was hurt or killed, or when damage was above $1,000.", pill)
    ui.small_sample_warning(df)
    if df.empty:
        st.stop()

    daily = metrics.daily_table(df, start, end)
    days = len(daily)

    # ---- KPI cards, with the change against the previous week when the range is long enough ----
    d = {}
    if days >= 14:
        last, before = week_totals(df, end)
        d["crashes"] = change(len(last), len(before), "pct")
        d["injured"] = change(last["injured"].sum(), before["injured"].sum(), "pct")
        d["injury_crashes"] = change(last["any_injury"].sum(), before["any_injury"].sum(), "pct")
        d["killed"] = change(last["killed"].sum(), before["killed"].sum(), "abs")
        d["fatal"] = change(last["any_fatal"].sum(), before["any_fatal"].sum(), "abs")

    ui.kpi_cards([
        ("Crashes", f"{len(df):,}", f"{len(df) / days:.0f} per day", "blue", "pulse", d.get("crashes")),
        ("People injured", f"{int(df['injured'].sum()):,}", f"{df['injured'].sum() / len(df) * 100:.0f} per 100 crashes", "orange", "person", d.get("injured")),
        ("Crashes with an injury", f"{df['any_injury'].mean() * 100:.0f}%", "the rest had no injury", "orange", "alert", d.get("injury_crashes")),
        ("People killed", f"{int(df['killed'].sum()):,}", "all road users", "red", "cross", d.get("killed")),
        ("Fatal crashes", f"{int(df['any_fatal'].sum()):,}", f"{df['any_fatal'].mean() * 1000:.1f} per 1,000 crashes", "darkred", "flag", d.get("fatal")),
    ])

    # ---- map and ranked hot spots ----
    ui.section("Hot spots")
    pick, style_pick = st.columns([3, 2])
    with pick:
        rank_label = st.radio("Rank by", list(RANK_BY), horizontal=True)
    with style_pick:
        plain = st.radio("Map style", ["Street map", "Plain (offline)"], horizontal=True) == "Plain (offline)"
    metric = RANK_BY[rank_label]

    cells = metrics.map_cells(df)
    if cells.empty:
        st.info("No crashes with coordinates in this selection.")
    else:
        map_col, list_col = st.columns([2.3, 1])
        with map_col:
            draw = charts.hotspot_plain if plain else charts.hotspot_map
            st.plotly_chart(draw(cells, metric, f"Where crashes cluster ({rank_label.lower()})", height=560), width="stretch")
        with list_col:
            named = cells[cells["street"] != "Unnamed"]
            spots = (named.groupby("street")[["crashes", "injured", "killed"]].sum().reset_index()
                     .sort_values([metric, "crashes"], ascending=False).head(15))
            ui.hotspot_panel(spots, metric, height=572)
        ui.note("Each dot is a patch of about 100 m. Long roads collect more crashes partly because they are long.")

    ui.insights(insights.overview(df, daily))

    # ---- four small trends ----
    ui.section("Trends")
    weekly_killed = df.set_index("date")["killed"].resample("W").sum()
    by_hour = df.groupby("hour").size().reindex(range(24), fill_value=0)
    a, b, c, e = st.columns(4)
    with a:
        st.plotly_chart(mini_trend(daily["date"], daily["crashes"], "Crashes per day", f"{daily['crashes'].mean():.0f} avg", config.CRASH), width="stretch")
    with b:
        st.plotly_chart(mini_trend(daily["date"], daily["injured"], "Injured per day", f"{daily['injured'].mean():.0f} avg", config.INJURY), width="stretch")
    with c:
        st.plotly_chart(mini_trend(weekly_killed.index, weekly_killed.values, "Killed per week", f"{int(weekly_killed.sum())} total", config.FATAL, kind="bar"), width="stretch")
    with e:
        st.plotly_chart(mini_trend(by_hour.index, by_hour.values, "Crashes by hour", f"peak {by_hour.idxmax():02d}:00", config.CRASH, kind="bar"), width="stretch")

    st.plotly_chart(charts.timeline(daily, "Crashes per day, with a 7-day average"), width="stretch")

    # ---- how serious is a typical crash ----
    ui.section("How bad is a typical crash?")
    left, right = st.columns(2)
    with left:
        shares = (df["injured"].clip(upper=4).value_counts(normalize=True).reindex(range(5), fill_value=0) * 100)
        t = shares.rename_axis("people").reset_index(name="share")
        t["people"] = t["people"].astype(str).replace({"4": "4+"})
        st.plotly_chart(charts.vbar(t, "people", "share", "People injured in one crash", color=config.INJURY, y_title="% of crashes",
                                    text=t["share"].round(0).astype(int).astype(str) + "%"), width="stretch")
    with right:
        sev = df["severity"].value_counts().reindex(["No injury", "Injury", "Fatal"], fill_value=0).rename_axis("severity").reset_index(name="crashes")
        fig = charts.hbar(sev, "crashes", "severity", "Crashes by outcome", x_title="Crashes", text="crashes", height=340)
        # draw each outcome in its own color: gray (none), orange (injury), red (fatal)
        order = sev.sort_values("crashes")["severity"].tolist()
        colors = {"No injury": config.NEUTRAL, "Injury": config.INJURY, "Fatal": config.FATAL}
        fig.update_traces(marker_color=[colors[s] for s in order])
        st.plotly_chart(fig, width="stretch")