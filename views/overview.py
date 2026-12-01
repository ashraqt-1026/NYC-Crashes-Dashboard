"""Page 1: the whole picture."""
import streamlit as st

from modules import charts, insights, metrics, ui


def show(df, start, end):
    ui.hero("NYC · 2024 · police-reported crashes", "Crashes on the Road",
            "A crash is in this data when someone was hurt or killed, or when damage was above $1,000.")
    ui.small_sample_warning(df)
    if df.empty:
        st.stop()

    daily = metrics.daily_table(df, start, end)
    days = len(daily)

    ui.kpis([
        ("Crashes", f"{len(df):,}", f"{len(df) / days:.0f} per day", ""),
        ("People injured", f"{int(df['injured'].sum()):,}", f"{df['injured'].sum() / len(df) * 100:.0f} per 100 crashes", ""),
        ("People killed", f"{int(df['killed'].sum()):,}", f"in {int(df['any_fatal'].sum()):,} fatal crashes", "red"),
        ("Crashes with an injury", f"{df['any_injury'].mean() * 100:.0f}%", "the rest had damage only", ""),
    ])

    ui.insights(insights.overview(df, daily))

    st.plotly_chart(charts.timeline(daily, "Crashes per day"), width="stretch")

    st.markdown("## How bad is a typical crash?")
    left, right = st.columns(2)
    with left:
        shares = (df["injured"].clip(upper=4).value_counts(normalize=True).reindex(range(5), fill_value=0) * 100)
        t = shares.rename_axis("people").reset_index(name="share")
        t["people"] = t["people"].astype(str).replace({"4": "4+"})
        st.plotly_chart(charts.vbar(t, "people", "share", "People injured in one crash", y_title="% of crashes",
                                    text=t["share"].round(0).astype(int).astype(str) + "%"), width="stretch")
    with right:
        sev = df["severity"].value_counts().reindex(["No injury", "Injury", "Fatal"], fill_value=0).rename_axis("severity").reset_index(name="crashes")
        fig = charts.hbar(sev, "crashes", "severity", "Crashes by outcome", x_title="Crashes", text="crashes", height=300)
        # draw each outcome in its own color: grey (none), amber (injury), red (fatal)
        order = sev.sort_values("crashes")["severity"].tolist()
        colors = {"No injury": "#5b6270", "Injury": "#d28e05", "Fatal": "#dc3c3d"}
        fig.update_traces(marker_color=[colors[s] for s in order])
        st.plotly_chart(fig, width="stretch")
