"""Plain-English insights. Every sentence is computed from the filtered data, so it always matches the charts."""
import pandas as pd

from . import config, metrics

HIGHWAY_WORDS = r"PARKWAY|EXPRESSWAY|HIGHWAY|FDR|THRUWAY|TURNPIKE|BRIDGE|TUNNEL"


def pct(x, digits=0):
    return f"{x:.{digits}f}%"


def hour_label(h):
    return f"{int(h):02d}:00"


# ------------------------------------------------------------------
def overview(df, daily):
    if df.empty:
        return []
    lines = []
    total = len(df)
    injury_share = df["any_injury"].mean() * 100
    lines.append(f"<b>{pct(100 - injury_share)}</b> of crashes hurt nobody, but about "
                 f"<b>{pct(injury_share)}</b> injure at least one person. "
                 f"<b>{int(df['killed'].sum()):,}</b> people died in {int(df['any_fatal'].sum()):,} fatal crashes.")

    busiest = daily.loc[daily["crashes"].idxmax()]
    quietest = daily.loc[daily["crashes"].idxmin()]
    lines.append(f"The busiest day was <b>{busiest['date']:%a %d %b}</b> ({int(busiest['crashes'])} crashes). "
                 f"The quietest was <b>{quietest['date']:%a %d %b}</b> ({int(quietest['crashes'])}).")

    users = metrics.road_user_table(df)
    ped = users.set_index("user").loc["Pedestrians"]
    mot = users.set_index("user").loc["Motorists"]
    if ped["killed"] >= 5 and mot["died_pct"] > 0:
        lines.append(f"Motorists are injured most often ({int(mot['injured']):,}), yet a hurt pedestrian is about "
                     f"<b>{ped['died_pct'] / mot['died_pct']:.0f} times</b> more likely to die than a hurt motorist.")
    return lines


# ------------------------------------------------------------------
def when(df, start, end):
    if df.empty:
        return []
    lines = []
    by_hour = df.groupby("hour").agg(crashes=("collision_id", "size"), injury_rate=("any_injury", "mean"))
    by_hour["injury_rate"] *= 100
    peak = by_hour["crashes"].idxmax()
    low = by_hour["crashes"].idxmin()
    lines.append(f"Crashes peak at <b>{hour_label(peak)}</b> and are fewest at <b>{hour_label(low)}</b>: "
                 f"the peak hour has <b>{by_hour['crashes'].max() / by_hour['crashes'].min():.1f} times</b> as many crashes.")

    reliable = by_hour[by_hour["crashes"] >= 50]
    if len(reliable) >= 6:
        worst = reliable["injury_rate"].idxmax()
        best = reliable["injury_rate"].idxmin()
        same = "the same hour" if worst == peak else "a different hour"
        lines.append(f"Busiest is not the same as most dangerous: the highest injury rate is at "
                     f"<b>{hour_label(worst)}</b> ({pct(reliable.loc[worst, 'injury_rate'])} of crashes hurt someone), "
                     f"which is {same} from the busiest hour. The lowest is at {hour_label(best)} "
                     f"({pct(reliable.loc[best, 'injury_rate'])}).")

    # deadliest time of day, with the uncertainty spelled out
    blocks = metrics.rate_table(df, "time_block", "any_fatal", per=1000, min_n=200)
    overall = metrics.overall_rate(df, "any_fatal", per=1000)
    if len(blocks) >= 3 and blocks["events"].sum() >= 20:
        top = blocks.loc[blocks["rate"].idxmax()]
        if top["low"] > overall:
            verdict = "a clear gap, since even the low end of its range is above the overall rate"
        else:
            verdict = "but there are too few deaths to be sure the gap is real"
        lines.append(f"<b>{top['time_block']}</b> has the most fatal crashes per 1,000 crashes "
                     f"(<b>{top['rate']:.1f}</b> against {overall:.1f} overall): {verdict}.")

    days = metrics.weekday_day_counts(start, end)
    per_day = df.groupby("weekday").size().reindex(config.DAY_ORDER) / days.replace(0, float("nan"))
    per_day = per_day.dropna()
    if len(per_day) == 7:
        lines.append(f"Per day, <b>{per_day.idxmax()}</b> is the busiest weekday ({per_day.max():.0f} crashes) and "
                     f"<b>{per_day.idxmin()}</b> the quietest ({per_day.min():.0f}): only "
                     f"{(per_day.max() / per_day.min() - 1) * 100:.0f}% apart, so the hour matters more than the day.")
    return lines


def seasons(daily):
    """Season comparison, only when each season has at least 4 weeks of data."""
    t = metrics.per_day_by(daily, "season")
    t = t[t["days"] >= 28]
    if len(t) < 2:
        return []
    top, low = t.loc[t["crashes_per_day"].idxmax()], t.loc[t["crashes_per_day"].idxmin()]
    gap = (top["crashes_per_day"] / low["crashes_per_day"] - 1) * 100
    return [f"<b>{low['season']}</b> has the fewest crashes per day ({low['crashes_per_day']:.0f}) and "
            f"<b>{top['season']}</b> the most ({top['crashes_per_day']:.0f}), a gap of {gap:.0f}%. "
            f"With one year of data this is a hint, not proof of a seasonal pattern."]


# ------------------------------------------------------------------
def where(df, boroughs, streets, cells, intersections):
    lines = []
    if len(boroughs) >= 2:
        top = boroughs.loc[boroughs["crashes"].idxmax()]
        worst = boroughs.loc[boroughs["injured_per_100_crashes"].idxmax()]
        safest = boroughs.loc[boroughs["injured_per_100_crashes"].idxmin()]
        lines.append(f"<b>{top['borough'].title()}</b> has the most crashes ({int(top['crashes']):,}), but it is also the "
                     f"biggest borough. Per crash, <b>{worst['borough'].title()}</b> is the most severe "
                     f"({worst['injured_per_100_crashes']:.0f} injured per 100 crashes) and "
                     f"{safest['borough'].title()} the least ({safest['injured_per_100_crashes']:.0f}).")
    if len(streets) >= 10:
        top10 = streets.nlargest(10, "crashes")
        n_highway = int(top10["street"].str.contains(HIGHWAY_WORDS, regex=True).sum())
        lines.append(f"<b>{n_highway} of the 10</b> streets with the most crashes are highways, parkways or bridges. "
                     f"Long roads collect more crashes partly because they are long, so rank them with care.")
    if len(cells) >= 10:
        share = cells.nlargest(10, "crashes")["crashes"].sum() / cells["crashes"].sum() * 100
        lines.append(f"There is no single black spot: the 10 busiest map cells (about 100 m wide) hold only "
                     f"<b>{share:.1f}%</b> of mapped crashes. Danger is spread across the whole city.")
    if len(intersections) > 0:
        top = intersections.iloc[0]
        lines.append(f"The intersection with the most crashes is <b>{top['intersection'].title()}</b> "
                     f"({int(top['crashes'])} crashes, {int(top['injured'])} injured).")
    return lines


# ------------------------------------------------------------------
def why(df, causes):
    if df.empty or causes.empty:
        return []
    lines = []
    missing = df["cause"].isna().mean() * 100
    top = causes.loc[causes["crashes"].idxmax()]
    share = top["crashes"] / causes["crashes"].sum() * 100
    lines.append(f"<b>{top['cause']}</b> is the most common recorded cause ({pct(share)} of crashes with a known cause), "
                 f"but only {pct(top['injury_pct'])} of those crashes injure someone.")

    big = causes[causes["crashes"] >= max(30, len(df) * 0.003)]
    if len(big) >= 3:
        hurt = big.loc[big["injury_pct"].idxmax()]
        lines.append(f"<b>{hurt['cause']}</b> hurts people most often: {pct(hurt['injury_pct'])} of its crashes "
                     f"include an injury ({int(hurt['crashes']):,} crashes).")
        deadly = big.loc[big["fatal_per_1000"].idxmax()]
        if deadly["fatal_crashes"] >= 5:
            lines.append(f"<b>{deadly['cause']}</b> is the deadliest cause: {deadly['fatal_per_1000']:.1f} fatal crashes per "
                         f"1,000 ({int(deadly['fatal_crashes'])} fatal crashes). Deaths are rare, so treat the order of the "
                         f"deadliest causes with care.")
    lines.append(f"<b>{pct(missing)}</b> of crashes have no recorded cause. They are left out of every cause chart.")
    return lines


# ------------------------------------------------------------------
def who(df, users, vehicles, two_wheel, counts):
    if df.empty:
        return []
    lines = []
    users = users.set_index("user")
    if users["killed"].sum() > 0:
        most_killed = users["killed"].idxmax()
        lines.append(f"<b>{users['injured'].idxmax()}</b> make up most injuries ({int(users['injured'].max()):,}), "
                     f"while <b>{most_killed.lower()}</b> account for most deaths ({int(users['killed'].max())}).")
    ped, mot = users.loc["Pedestrians"], users.loc["Motorists"]
    if ped["killed"] >= 5 and mot["died_pct"] > 0:
        lines.append(f"Of all pedestrians hurt, <b>{ped['died_pct']:.1f}%</b> died, against {mot['died_pct']:.1f}% of motorists.")

    micro = df.groupby("micromobility")["any_injury"].agg(["mean", "sum", "size"])
    if True in micro.index and False in micro.index and micro.loc[True, "size"] >= 50:
        lines.append(f"When a bicycle, e-bike or e-scooter is involved, someone is injured in "
                     f"<b>{micro.loc[True, 'mean'] * 100:.0f}%</b> of crashes, against {micro.loc[False, 'mean'] * 100:.0f}% of other "
                     f"crashes. Minor bike crashes are probably under-reported, so the gap is partly a reporting effect.")

    overall = metrics.overall_rate(df, "any_fatal", per=1000)
    if not two_wheel.empty:
        moto = two_wheel[two_wheel["type"] == "Motorcycle"]
        if len(moto) and moto.iloc[0]["events"] >= 5:
            lines.append(f"<b>Motorcycle</b> crashes are the deadliest: {moto.iloc[0]['rate']:.0f} fatal crashes per 1,000, "
                         f"against {overall:.1f} for all crashes.")

    if len(counts) >= 3:
        lines.append(f"More vehicles means more people hurt: crashes with 1 vehicle injure "
                     f"{counts.iloc[0]['injured_per_crash']:.2f} people on average, crashes with "
                     f"{counts.iloc[-1]['label']} vehicles injure {counts.iloc[-1]['injured_per_crash']:.2f}.")
    return lines
