"""Page 5: who is involved?"""
import pandas as pd
import streamlit as st

from modules import charts, config, insights, metrics, ui


def two_wheeler_table(df):
    """Injury and fatal rates for each kind of two-wheeler (a crash with two kinds counts in both)."""
    rows = []
    for kind in config.TWO_WHEELERS:
        sub = df[df[[f"vehicle_{i}" for i in range(1, 6)]].eq(kind).any(axis=1)]
        if len(sub) == 0:
            continue
        inj = metrics.rate_table(sub.assign(all=1), "all", "any_injury", per=100).iloc[0]
        fat = metrics.rate_table(sub.assign(all=1), "all", "any_fatal", per=1000).iloc[0]
        rows.append({"type": kind, "n": len(sub), "events": fat["events"], "rate": fat["rate"], "low": fat["low"], "high": fat["high"],
                     "injury_rate": inj["rate"], "injury_low": inj["low"], "injury_high": inj["high"], "injury_events": inj["events"]})
    return pd.DataFrame(rows)


def show(df, start, end):
    ui.hero("Who?", "Road users and vehicles", "Who gets hurt, who dies, and which vehicles are in the crash.")
    ui.small_sample_warning(df)
    if df.empty:
        st.stop()

    users = metrics.road_user_table(df)
    vehicles = metrics.vehicle_table(df)
    two = two_wheeler_table(df)
    counts = metrics.vehicles_count_table(df)
    ui.insights(insights.who(df, users, vehicles, two, counts))

    # ---- road users ----
    st.markdown("## Pedestrians, cyclists and motorists")
    a, b, c = st.columns(3)
    with a:
        st.plotly_chart(charts.user_bars(users, "injured", "People injured", "People", config.INJURY), width="stretch")
    with b:
        st.plotly_chart(charts.user_bars(users, "killed", "People killed", "People", config.FATAL), width="stretch")
    with c:
        st.plotly_chart(charts.user_bars(users, "died_pct", "% of those hurt who died", "%", config.FATAL, fmt=".1f"), width="stretch")
    ui.note("The percentage is deaths among people hurt or killed, not among everyone who travels that way.")

    rows = []
    for user, col in [("Pedestrians", "pedestrians_hurt"), ("Cyclists", "cyclists_hurt"), ("Motorists", "motorists_hurt")]:
        by_hour = df.groupby("hour")[col].sum().reindex(range(24), fill_value=0)
        total = by_hour.sum()
        if total > 0:
            rows.append(pd.DataFrame({"hour": by_hour.index, "user": user, "share": by_hour.values / total * 100}))
    if rows:
        st.plotly_chart(charts.user_hour_lines(pd.concat(rows), "When each group is hurt (share of the group's casualties by hour)"), width="stretch")

    # ---- vehicles ----
    st.markdown("## Vehicles")
    left, right = st.columns(2)
    with left:
        main = df["main_vehicle"].value_counts().rename_axis("vehicle").reset_index(name="crashes")
        main = main[~main["vehicle"].isin(["Unknown"])].head(10)
        st.plotly_chart(charts.hbar(main, "crashes", "vehicle", "Main vehicle (first vehicle listed)", text="crashes", height=400), width="stretch")
    with right:
        st.plotly_chart(charts.vbar(counts, "label", "injured_per_crash", "People injured per crash, by number of vehicles",
                                    x_title="Vehicles in the crash", y_title="Injured per crash",
                                    text=counts["injured_per_crash"].round(2).astype(str), color=config.INJURY, height=400), width="stretch")
    ui.note("The first vehicle listed is not necessarily the one at fault.")

    min_default = max(20, int(len(df) * 0.002))
    left, right = st.columns(2)
    with left:
        t = vehicles[vehicles["crashes"] >= min_default].nlargest(10, "injury_pct")
        if len(t):
            st.plotly_chart(charts.hbar(t, "injury_pct", "vehicle", f"% of crashes with an injury, by vehicle type ({min_default}+ crashes)",
                                        text=t["injury_pct"].round(0).astype(int).astype(str) + "%", color=config.INJURY, height=420), width="stretch")
    with right:
        t = vehicles[vehicles["crashes"] >= min_default].nlargest(10, "crashes")
        st.plotly_chart(charts.hbar(t, "crashes", "vehicle", "Crashes involving each vehicle type (any of the vehicles)", text="crashes", height=420), width="stretch")

    # ---- two-wheelers ----
    st.markdown("## Bikes, e-bikes, scooters and motorcycles")
    if two.empty:
        st.info("No two-wheelers in these crashes.")
    else:
        left, right = st.columns(2)
        with left:
            inj = two.assign(rate=two["injury_rate"], low=two["injury_low"], high=two["injury_high"], events=two["injury_events"])
            st.plotly_chart(charts.rate_bars(inj, "type", "% of crashes with an injury", "%", color=config.INJURY, order=config.TWO_WHEELERS), width="stretch")
        with right:
            st.plotly_chart(charts.rate_bars(two, "type", "Fatal crashes per 1,000 crashes", "per 1,000", color=config.FATAL, order=config.TWO_WHEELERS), width="stretch")
        ui.note("A crash with two kinds of vehicle counts in both. Fatal counts are small, so read the whiskers (hover for numbers).", warn=True)

    # ---- combinations ----
    st.markdown("## Which vehicles crash together?")
    combos = metrics.combo_table(df)
    left, right = st.columns(2)
    with left:
        st.plotly_chart(charts.hbar(combos.nlargest(10, "crashes"), "crashes", "vehicle_combo", "10 most common vehicle combinations", text="crashes", height=420), width="stretch")
    with right:
        big = combos[combos["crashes"] >= max(20, int(len(df) * 0.002))]
        if len(big):
            top = big.nlargest(10, "injured_per_crash")
            st.plotly_chart(charts.hbar(top, "injured_per_crash", "vehicle_combo", "Most injured per crash (common combinations only)",
                                        text=top["injured_per_crash"].round(2), color=config.INJURY, height=420, fmt=".1f"), width="stretch")