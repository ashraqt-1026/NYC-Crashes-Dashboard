"""Page 2: when do crashes happen?"""
import numpy as np
import pandas as pd
import streamlit as st

from modules import charts, config, insights, metrics, ui


def show(df, start, end):
    ui.hero("When?", "Hours, days and seasons", "Compare per day, not raw totals: months and weekdays do not occur equally often.")
    ui.small_sample_warning(df)
    if df.empty:
        st.stop()

    daily = metrics.daily_table(df, start, end)
    ui.insights(insights.when(df, start, end) + insights.seasons(daily))

    # ---- hour x weekday heat maps ----
    st.markdown("## The week at a glance")
    view = st.radio("Show", ["Average crashes", "% of crashes with an injury"], horizontal=True, label_visibility="collapsed")
    if view == "Average crashes":
        table = metrics.hour_weekday_table(df, start, end, "count")
        st.plotly_chart(charts.heat(table, "Average crashes in each weekday and hour", config.CRASH_SCALE, "crashes"), width="stretch")
    else:
        table = metrics.hour_weekday_table(df, start, end, "injury")
        st.plotly_chart(charts.heat(table, "% of crashes with an injury, by weekday and hour", config.INJURY_SCALE, "% injury", fmt=".0f"), width="stretch")
        ui.note("Some cells hold few crashes, so single bright cells can be chance. Read the broad bands.", warn=True)

    # ---- busiest vs most dangerous ----
    st.markdown("## Busiest is not always most dangerous")
    by_hour = df.groupby("hour").agg(crashes=("collision_id", "size"), injury_rate=("any_injury", "mean"),
                                     fatal=("any_fatal", "sum")).reindex(range(24)).reset_index()
    by_hour["injury_rate"] *= 100
    reliable = by_hour[by_hour["crashes"] >= 50]
    left, right = st.columns(2)
    with left:
        peak = int(by_hour.loc[by_hour["crashes"].idxmax(), "hour"])
        st.plotly_chart(charts.hour_bars(by_hour, "crashes", "How many crashes", "Crashes", highlight=peak), width="stretch")
    with right:
        st.plotly_chart(charts.hour_lines(reliable, "injury_rate", "How often someone is hurt", "% of crashes with an injury", color=config.INJURY), width="stretch")

    # ---- deadliest time of day ----
    st.markdown("## When are crashes deadliest?")
    blocks = metrics.rate_table(df, "time_block", "any_fatal", per=1000, min_n=50)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(charts.rate_bars(blocks, "time_block", "Fatal crashes per 1,000 crashes", "per 1,000", color=config.FATAL,
                                         order=config.TIME_BLOCKS), width="stretch")
    with right:
        inj = metrics.rate_table(df, "time_block", "any_injury", per=100, min_n=50)
        st.plotly_chart(charts.rate_bars(inj, "time_block", "% of crashes with an injury", "%", color=config.INJURY, order=config.TIME_BLOCKS), width="stretch")
    ui.note("Whiskers show the 95% range a rate could plausibly take. If two whiskers overlap, the difference may be chance. "
            "Hover a bar to see how many crashes it rests on.")

    # ---- weekday vs weekend ----
    st.markdown("## Weekdays and weekends")
    counts = df.groupby(["is_weekend", "hour"]).size().rename("n").reset_index()
    day_totals = daily.groupby(daily["date"].dt.dayofweek >= 5).size()
    counts["per_day"] = counts["n"] / counts["is_weekend"].map(day_totals)
    counts["type"] = np.where(counts["is_weekend"], "Weekend", "Weekday")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(charts.daytype_lines(counts, "Average crashes per day, by hour"), width="stretch")
    with right:
        by_day = metrics.per_day_by(daily, "weekday").set_index("weekday").reindex(config.DAY_ORDER).reset_index()
        st.plotly_chart(charts.vbar(by_day, "weekday", "crashes_per_day", "Average crashes per day, by weekday",
                                    y_title="Crashes per day", text=by_day["crashes_per_day"].round(0).astype("Int64").astype(str)), width="stretch")

    # ---- months and seasons ----
    st.markdown("## Months and seasons")
    by_month = metrics.per_day_by(daily, "month")
    by_month = by_month[by_month["days"] >= 7]
    by_season = metrics.per_day_by(daily, "season")
    by_season = by_season[by_season["days"] >= 28]
    if len(by_month) < 2:
        ui.note("The selected dates cover less than two months, so there is no monthly pattern to show.")
    else:
        by_month["name"] = by_month["month"].map(lambda m: config.MONTH_NAMES[m - 1])
        left, right = st.columns(2)
        with left:
            st.plotly_chart(charts.vbar(by_month, "name", "crashes_per_day", "Average crashes per day, by month",
                                        y_title="Crashes per day", text=by_month["crashes_per_day"].round(0).astype(int).astype(str)), width="stretch")
        with right:
            if len(by_season) >= 2:
                by_season = by_season.set_index("season").reindex([s for s in config.SEASON_ORDER if s in by_season["season"].values]).reset_index()
                st.plotly_chart(charts.vbar(by_season, "season", "crashes_per_day", "Average crashes per day, by season",
                                            y_title="Crashes per day", text=by_season["crashes_per_day"].round(0).astype(int).astype(str)), width="stretch")
            else:
                ui.note("Season comparison needs at least two seasons with 4 weeks of data each.")

        # severity by season: rates with intervals
        sev = df.copy()
        sev = sev[sev["season"].isin(by_season["season"])] if len(by_season) >= 2 else sev
        if sev["season"].nunique() >= 2:
            left, right = st.columns(2)
            with left:
                inj = metrics.rate_table(sev, "season", "any_injury", per=100, min_n=100)
                st.plotly_chart(charts.rate_bars(inj, "season", "% of crashes with an injury, by season", "%", color=config.INJURY, order=config.SEASON_ORDER), width="stretch")
            with right:
                fat = metrics.rate_table(sev, "season", "any_fatal", per=1000, min_n=100)
                st.plotly_chart(charts.rate_bars(fat, "season", "Fatal crashes per 1,000, by season", "per 1,000", color=config.FATAL, order=config.SEASON_ORDER), width="stretch")
            ui.note("Deaths are rare (tens per season), so season-to-season differences in fatal rates are weak evidence.", warn=True)