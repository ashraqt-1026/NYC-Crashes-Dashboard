"""Page 4: why do crashes happen?"""
import pandas as pd
import streamlit as st

from modules import charts, config, insights, metrics, ui

WATCH = ["Driver Inattention/Distraction", "Unsafe Speed", "Alcohol Involvement",
         "Failure to Yield Right-of-Way", "Traffic Control Disregarded"]


def show(df, start, end):
    ui.hero("Why?", "Causes", "The cause is the officer's judgement for the first vehicle, and about one crash in four has none recorded.")
    ui.small_sample_warning(df)
    causes = metrics.cause_table(df)
    if df.empty or causes.empty:
        st.info("No recorded causes for these filters.")
        st.stop()

    ui.insights(insights.why(df, causes))

    min_default = min(500, max(20, int(len(df) * 0.003)))
    min_crashes = st.slider("Only causes with at least this many crashes (small counts give unstable rates)", 10, 500, min_default, step=10)
    big = causes[causes["crashes"] >= min_crashes]

    st.markdown("## Common is not the same as dangerous")
    left, right = st.columns(2)
    with left:
        top = causes.nlargest(10, "crashes")
        st.plotly_chart(charts.hbar(top, "crashes", "cause", "10 most common causes", text="crashes", height=420), width="stretch")
    with right:
        if big.empty:
            st.info("No cause has that many crashes. Lower the number.")
        else:
            hurt = big.nlargest(10, "injury_pct")
            st.plotly_chart(charts.hbar(hurt, "injury_pct", "cause", "Causes that hurt someone most often (% of their crashes)",
                                        text=hurt["injury_pct"].round(0).astype(int).astype(str) + "%", color=config.INJURY, height=420), width="stretch")

    if len(big) >= 3:
        st.plotly_chart(charts.cause_bubbles(big, "Each bubble is a cause: further right = more common, higher = hurts more often, bigger = more fatal crashes"), width="stretch")

    st.markdown("## Which causes kill?")
    known = df.dropna(subset=["cause"])
    fatal = metrics.rate_table(known, "cause", "any_fatal", per=1000, min_n=min_crashes)
    fatal = fatal[fatal["events"] > 0].nlargest(10, "rate").sort_values("rate")
    if fatal.empty:
        st.info("No fatal crashes among causes with that many crashes.")
    else:
        fig = charts.rate_bars(fatal, "cause", "Fatal crashes per 1,000 crashes, with 95% range", "per 1,000", color=config.FATAL, height=420)
        fig.update_xaxes(tickangle=-30)
        st.plotly_chart(fig, width="stretch")
        ui.note("These rates rest on very few deaths (hover for the numbers). Overlapping whiskers mean the order may be chance.", warn=True)

    st.markdown("## Causes through the day")
    options = [c for c in WATCH if c in causes["cause"].values]
    picked = st.multiselect("Causes to compare", sorted(causes["cause"]), default=options[:4], max_selections=5)
    if picked:
        per_hour = known.groupby(["hour", "cause"]).size().rename("n").reset_index()
        per_hour["share"] = per_hour["n"] / per_hour.groupby("hour")["n"].transform("sum") * 100
        st.plotly_chart(charts.cause_share_lines(per_hour, picked, "Share of each hour's crashes"), width="stretch")