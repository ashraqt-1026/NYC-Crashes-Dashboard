"""Page 3: where do crashes happen?"""
import streamlit as st

from modules import charts, config, insights, metrics, ui


def show(df, start, end):
    ui.hero("Where?", "Boroughs, streets and hot spots", "Counts depend on size and traffic, so boroughs are also shown per resident and per crash.")
    ui.small_sample_warning(df)
    if df.empty:
        st.stop()

    boroughs = metrics.borough_table(df)
    streets = metrics.street_table(df, "street")
    cells = metrics.map_cells(df)
    inter = metrics.street_table(df, "intersection")
    inter = inter.groupby("intersection").agg(crashes=("crashes", "sum"), injured=("injured", "sum"), borough=("borough", "first")).reset_index()
    inter = inter.sort_values("crashes", ascending=False)
    ui.insights(insights.where(df, boroughs, streets, cells, inter))

    # ---- boroughs ----
    st.markdown("## Boroughs")
    left, mid, right = st.columns(3)
    boroughs["name"] = boroughs["borough"].str.title()
    with left:
        st.plotly_chart(charts.hbar(boroughs, "crashes", "name", "Crashes", text="crashes", height=300), width="stretch")
    with mid:
        st.plotly_chart(charts.hbar(boroughs, "crashes_per_100k", "name", "Crashes per 100,000 residents", text=boroughs["crashes_per_100k"].round(0).astype(int),
                                    color=config.CRASH, height=300), width="stretch")
    with right:
        st.plotly_chart(charts.hbar(boroughs, "injured_per_100_crashes", "name", "People injured per 100 crashes",
                                    text=boroughs["injured_per_100_crashes"].round(0).astype(int), color=config.INJURY, height=300), width="stretch")
    ui.note("Population is the 2024 Census estimate. Residents are not the same as road users: Manhattan has many commuters and visitors.")

    # ---- map ----
    st.markdown("## Map of hot spots")
    c1, c2 = st.columns([1, 1])
    mode = c1.radio("Map type", ["Top cells", "Density", "Top cells, plain (no internet)"], horizontal=True)
    if mode != "Density":
        metric_label = c2.radio("Rank cells by", ["People injured", "Crashes", "People killed"], horizontal=True)
        metric = {"People injured": "injured", "Crashes": "crashes", "People killed": "killed"}[metric_label]
        how_many = st.slider("Number of cells to show", 20, 300, 150, step=10)
        top = cells[cells[metric] > 0].nlargest(how_many, metric)
        title = f"{len(top)} cells (about 100 m wide) with the most {metric_label.lower()}"
        if top.empty:
            st.info("No cells to show for these filters.")
        elif mode == "Top cells":
            st.plotly_chart(charts.hotspot_map(top, metric, title), width="stretch")
            ui.note("Hover a dot to see the street. The street map needs an internet connection; if it stays empty, use the plain version.")
        else:
            st.plotly_chart(charts.hotspot_plain(top, metric, title), width="stretch")
    else:
        geo = df.dropna(subset=["latitude", "longitude"])
        st.plotly_chart(charts.density_map(geo, "Where crashes concentrate (brighter = more crashes)"), width="stretch")
        ui.note("The street map needs an internet connection.")

    # ---- streets ----
    st.markdown("## Streets")
    min_default = min(300, max(10, int(len(df) * 0.001)))
    min_crashes = st.slider("Only streets with at least this many crashes (for the severity chart)", 5, 300, min_default, step=5)
    left, right = st.columns(2)
    with left:
        top = streets.nlargest(10, "crashes")
        st.plotly_chart(charts.hbar(top, "crashes", "label", "10 streets with the most crashes", text="crashes"), width="stretch")
    with right:
        big = streets[streets["crashes"] >= min_crashes]
        if big.empty:
            st.info("No street has that many crashes. Lower the number.")
        else:
            risky = big.nlargest(10, "injured_per_100_crashes")
            st.plotly_chart(charts.hbar(risky, "injured_per_100_crashes", "label", f"Most injured per 100 crashes ({min_crashes}+ crashes)",
                                        text=risky["injured_per_100_crashes"].round(0).astype(int), color=config.INJURY), width="stretch")
    ui.note("Street names are cleaned: house numbers removed and abbreviations written in full (AVE to AVENUE).")

    # ---- intersections ----
    st.markdown("## Intersections")
    if inter.empty:
        st.info("No crashes with two named streets for these filters.")
    else:
        top = inter.head(10).copy()
        top["label"] = top["intersection"].str.title()
        left, right = st.columns(2)
        with left:
            st.plotly_chart(charts.hbar(top, "crashes", "label", "10 intersections with the most crashes", text="crashes", height=420), width="stretch")
        with right:
            hurt = inter.nlargest(10, "injured").copy()
            hurt["label"] = hurt["intersection"].str.title()
            st.plotly_chart(charts.hbar(hurt, "injured", "label", "10 intersections with the most people injured", color=config.INJURY, text="injured", height=420), width="stretch")
        ui.note("Only crashes recorded with both a street and a cross street are counted here, so these are minimums.")