"""Page 6: how the data was cleaned and what it cannot tell you."""
import pandas as pd
import streamlit as st

from modules import ui


def show(df, report):
    ui.hero("About the data", "How it was cleaned, and its limits", "Read this before quoting any number from the dashboard.")

    st.markdown("## The file")
    ui.kpis([
        ("Rows", f"{report['rows']:,}", report["source_label"], "gray"),
        ("From", report["date_min"], "first crash", "gray"),
        ("To", report["date_max"], "last crash", "gray"),
        ("Duplicates removed", f"{report['duplicates_dropped']:,}", "by collision_id", "gray"),
    ])

    st.markdown("## What the cleaning did")
    methods = report["borough_methods"]
    fmt = lambda x: "n/a" if x is None else f"{x * 100:.1f}%"
    steps = pd.DataFrame([
        ["Dates", "Joined crash_date and crash_time into one timestamp; added hour, weekday, month, season, time of day."],
        ["Coordinates", f"{report['bad_coordinates']:,} points at (0, 0) or outside New York City were set to missing."],
        ["Street names", f"{report['street_names_before']:,} spellings became {report['street_names_after']:,} after removing house numbers and writing abbreviations in full."],
        ["Missing borough", f"{report['borough_missing_raw']:,} crashes had no borough. {report['borough_from_coordinates']:,} were recovered from the map and "
                            f"{report['borough_from_streets']:,} from street names. {report['borough_unknown']:,} stay UNKNOWN."],
        ["Causes", f"'Unspecified', 'Does Not Apply' and stray numbers are treated as missing ({report['cause_missing_pct']:.1f}% of crashes)."],
        ["Vehicle types", "Hundreds of free-text spellings were grouped into 13 types. Unlisted spellings became 'Other'."],
        ["Injury totals", f"In {report['injury_total_gap_rows']:,} crashes the official total is larger than pedestrians + cyclists + motorists "
                          f"(other people hurt). Official totals are used everywhere; road-user charts use the three groups."],
    ], columns=["Step", "What happened"])
    st.table(steps.set_index("Step"))

    st.markdown("## How reliable are the recovered boroughs?")
    check = pd.DataFrame([
        ["Map (nearest 5 crashes)", fmt(methods["coords_accuracy"]), "100%", "Hold out whole 1 km squares, then predict them"],
        ["Street / intersection name", fmt(methods["street_accuracy"]), fmt(methods["street_coverage"]), "Hide 10% of known rows, then predict them"],
    ], columns=["Method", "Accuracy", "Coverage", "Test"])
    st.table(check.set_index("Method"))
    ui.note("The map method runs first. Street names are used only for crashes without coordinates. "
            "Use 'Only reported boroughs' in the sidebar to see results without any recovered value.")
    source = df["borough_source"].value_counts().rename_axis("Borough came from").reset_index(name="Crashes")
    st.table(source.set_index("Borough came from"))

    st.markdown("## Limits")
    st.markdown("""
- Only **police-reported** crashes are included. Minor ones, and many bike crashes without injury, are missing.
- There is **no traffic volume**, so we cannot say which hour, street or vehicle is riskiest *per trip*. "Dangerous" here means how serious a crash tends to be.
- Causes are the officer's judgement, and many are missing.
- **One year only**: no trends, and rare events such as deaths are noisy. Rates show a 95% range where it matters.
- Boroughs per resident use Census estimates; residents are not road users.
- The first vehicle listed is not necessarily the one at fault.
""")

    st.markdown("## Reading the charts")
    st.markdown("""
- **% of crashes with an injury** = crashes with at least one injured person ÷ all crashes.
- **Per 1,000** = fatal crashes ÷ crashes × 1,000.
- **Whiskers** are 95% Wilson intervals: the range a rate could plausibly take. Overlap means the difference may be chance.
- **Per day** comparisons divide by the number of days, so months and weekdays of different length compare fairly.
""")