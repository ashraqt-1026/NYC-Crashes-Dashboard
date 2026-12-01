"""All charts. Each function takes a small table and returns a plotly figure."""
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

from . import config

# Colors come from config: blue = crashes, orange = injuries, red = deaths, gray = neutral
CATEGORY_COLORS = config.CATEGORY_COLORS


def style(fig, height=380, title=None, legend=False):
    """One look for every chart."""
    fig.update_layout(
        height=height,
        title=dict(text=title, x=0.01, xanchor="left", font=dict(size=15, color=config.TEXT)) if title else None,
        paper_bgcolor=config.CARD, plot_bgcolor=config.CARD,
        font=dict(family="Inter, sans-serif", color=config.TEXT, size=12),
        margin=dict(l=10, r=20, t=52 if title else 20, b=10),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="right", x=1, title=None),
        hoverlabel=dict(bgcolor=config.BG, bordercolor=config.GRID, font=dict(color=config.TEXT)),
        bargap=0.35,
    )
    fig.update_xaxes(gridcolor=config.GRID, zerolinecolor=config.GRID, linecolor=config.GRID,
                     tickfont=dict(color=config.MUTED), title_font=dict(color=config.MUTED))
    fig.update_yaxes(gridcolor=config.GRID, zerolinecolor=config.GRID, linecolor=config.GRID,
                     tickfont=dict(color=config.MUTED), title_font=dict(color=config.MUTED))
    try:
        fig.update_layout(barcornerradius=4)
    except Exception:
        pass
    return fig


# ------------------------------------------------------------------
# Generic bars
# ------------------------------------------------------------------
def hbar(t, x, y, title, color=config.CRASH, x_title=None, text=None, hover=None, height=None, fmt=",.0f"):
    """Horizontal bars, largest on top."""
    t = t.copy()
    if text is not None and not isinstance(text, str):
        t["_text"] = list(text)      # keep the labels attached to their rows when sorting
        text = "_text"
    t = t.sort_values(x)
    fig = px.bar(t, x=x, y=y, orientation="h", text=text, hover_data=hover)
    fig.update_traces(marker_color=color, marker_line_color=config.CARD, marker_line_width=2,
                      textposition="outside", textfont=dict(color=config.TEXT),
                      cliponaxis=False)
    fig.update_xaxes(title=x_title, tickformat=fmt, range=[0, t[x].max() * 1.3])   # room for the value labels
    fig.update_yaxes(title=None)
    return style(fig, height or max(260, 34 * len(t) + 70), title)


def vbar(t, x, y, title, color=config.CRASH, x_title=None, y_title=None, text=None, height=340, fmt=None):
    fig = px.bar(t, x=x, y=y, text=text)
    fig.update_traces(marker_color=color, marker_line_color=config.CARD, marker_line_width=2,
                      textposition="outside", textfont=dict(color=config.TEXT), cliponaxis=False)
    fig.update_xaxes(title=x_title, type="category")
    fig.update_yaxes(title=y_title, tickformat=fmt)
    return style(fig, height, title)


def rate_bars(t, x, title, y_title, color=config.CRASH, order=None, height=340):
    """Bars with 95% interval whiskers; hover shows n."""
    if order is not None:
        t = t.set_index(x).reindex(order).dropna(subset=["n"]).reset_index()
    fig = go.Figure(go.Bar(
        x=t[x], y=t["rate"], marker_color=color, marker_line_color=config.CARD, marker_line_width=2,
        error_y=dict(type="data", symmetric=False, array=t["high"] - t["rate"], arrayminus=t["rate"] - t["low"],
                     color=config.MUTED, thickness=1.2, width=4),
        customdata=np.stack([t["n"], t["events"], t["low"], t["high"]], axis=-1),
        hovertemplate="<b>%{x}</b><br>rate %{y:.1f}<br>95% range %{customdata[2]:.1f} to %{customdata[3]:.1f}"
                      "<br>%{customdata[1]:,.0f} of %{customdata[0]:,.0f} crashes<extra></extra>"))
    fig.update_yaxes(title=y_title, rangemode="tozero")
    return style(fig, height, title)


# ------------------------------------------------------------------
# When
# ------------------------------------------------------------------
def heat(table, title, scale, label, fmt=".1f", height=330):
    fig = px.imshow(table.values, x=[f"{h:02d}" for h in table.columns], y=list(table.index),
                    color_continuous_scale=scale, aspect="auto", labels=dict(x="Hour of day", y="", color=label))
    fig.update_traces(hovertemplate="%{y}, %{x}:00<br>" + label + ": %{z:" + fmt + "}<extra></extra>",
                      xgap=2, ygap=2)
    fig.update_layout(coloraxis_colorbar=dict(title=None, thickness=10, len=0.9, tickfont=dict(color=config.MUTED)))
    fig.update_xaxes(type="category", dtick=2)
    return style(fig, height, title)


def timeline(daily, title):
    """Every day of the year plus a 7-day average."""
    d = daily.copy()
    d["avg7"] = d["crashes"].rolling(7, center=True, min_periods=3).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d["date"], y=d["crashes"], name="Each day", mode="lines",
                             line=dict(color=config.NEUTRAL, width=1),
                             hovertemplate="%{x|%a %d %b}: %{y:.0f} crashes<extra></extra>"))
    fig.add_trace(go.Scatter(x=d["date"], y=d["avg7"], name="7-day average", mode="lines",
                             line=dict(color=config.CRASH, width=2.5),
                             hovertemplate="%{x|%d %b}: %{y:.0f} (7-day avg)<extra></extra>"))
    fig.update_yaxes(title="Crashes per day", rangemode="tozero")
    return style(fig, 340, title, legend=True)


def hour_lines(t, y, title, y_title, color=config.CRASH, height=320):
    fig = go.Figure(go.Scatter(x=t["hour"], y=t[y], mode="lines+markers", line=dict(color=color, width=2),
                               marker=dict(size=7, color=color, line=dict(color=config.CARD, width=2)),
                               hovertemplate="%{x}:00 - %{y:.1f}<extra></extra>"))
    fig.update_xaxes(title="Hour of day", dtick=2)
    fig.update_yaxes(title=y_title, rangemode="tozero")
    return style(fig, height, title)


def hour_bars(t, y, title, y_title, highlight=None, height=320):
    """Hourly bars; `highlight` is an hour drawn brighter."""
    colors = ["#BAE6FD" if h == highlight else config.CRASH for h in t["hour"]]
    fig = go.Figure(go.Bar(x=t["hour"], y=t[y], marker_color=colors, marker_line_color=config.CARD,
                           marker_line_width=1, hovertemplate="%{x}:00 - %{y:,.1f}<extra></extra>"))
    fig.update_xaxes(title="Hour of day", dtick=2)
    fig.update_yaxes(title=y_title)
    return style(fig, height, title)


def daytype_lines(t, title):
    fig = go.Figure()
    for name, color in config.DAYTYPE_COLORS.items():
        part = t[t["type"] == name]
        fig.add_trace(go.Scatter(x=part["hour"], y=part["per_day"], name=name, mode="lines+markers",
                                 line=dict(color=color, width=2),
                                 marker=dict(size=7, color=color, line=dict(color=config.CARD, width=2)),
                                 hovertemplate=name + " %{x}:00 - %{y:.1f} crashes<extra></extra>"))
    fig.update_xaxes(title="Hour of day", dtick=2)
    fig.update_yaxes(title="Average crashes per day", rangemode="tozero")
    return style(fig, 340, title, legend=True)


# ------------------------------------------------------------------
# Where
# ------------------------------------------------------------------
def hotspot_map(cells, metric, title, height=560):
    """Dots are colored by what is ranked: blue = crashes, orange = injured, red = killed."""
    fig = px.scatter_map(cells, lat="lat", lon="lon", size=metric, color=metric, hover_name="street",
                         hover_data={"crashes": True, "injured": True, "killed": True, "lat": False, "lon": False},
                         color_continuous_scale=config.MAP_SCALES[metric], size_max=22, zoom=9.6,
                         map_style="carto-darkmatter")
    fig.update_layout(coloraxis_colorbar=dict(title=None, thickness=10, len=0.6, tickfont=dict(color=config.MUTED)))
    return style(fig, height, title)


def hotspot_plain(cells, metric, title, height=560):
    """Same hot spots on plain axes: needs no internet connection."""
    fig = px.scatter(cells, x="lon", y="lat", size=metric, color=metric, hover_name="street",
                     hover_data={"crashes": True, "injured": True, "killed": True, "lat": False, "lon": False},
                     color_continuous_scale=config.MAP_SCALES[metric], size_max=20)
    fig.update_traces(marker=dict(line=dict(color=config.CARD, width=1)))
    fig.update_xaxes(title=None, showticklabels=False, showgrid=False)
    fig.update_yaxes(title=None, showticklabels=False, showgrid=False, scaleanchor="x", scaleratio=1 / np.cos(np.radians(40.7)))
    fig.update_layout(coloraxis_colorbar=dict(title=None, thickness=10, len=0.6, tickfont=dict(color=config.MUTED)))
    return style(fig, height, title)


def density_map(geo, title, height=560):
    fig = px.density_map(geo, lat="latitude", lon="longitude", radius=7, zoom=9.6,
                         color_continuous_scale=config.MAP_SCALES["crashes"], map_style="carto-darkmatter")
    fig.update_layout(coloraxis_showscale=False)
    return style(fig, height, title)


# ------------------------------------------------------------------
# Why
# ------------------------------------------------------------------
def cause_bubbles(t, title):
    """Common (x) vs how often someone is hurt (y); bubble size is fatal crashes."""
    top = t.nlargest(6, "crashes")["cause"].tolist()
    t = t.copy()
    t["label"] = np.where(t["cause"].isin(top), t["cause"].str.replace(r"/.*", "", regex=True), "")
    fig = px.scatter(t, x="crashes", y="injury_pct", size=t["fatal_crashes"] + 1, text="label",
                     hover_name="cause", hover_data={"crashes": True, "injury_pct": ":.0f",
                                                     "fatal_crashes": True, "label": False},
                     log_x=True, size_max=34)
    fig.update_traces(marker=dict(color=config.CRASH, opacity=0.75, line=dict(color=config.CARD, width=2)),
                      textposition="top center", textfont=dict(color=config.TEXT, size=11))
    fig.update_xaxes(title="Crashes with this cause (log scale)")
    fig.update_yaxes(title="% of these crashes with an injury", rangemode="tozero")
    return style(fig, 460, title)


def cause_share_lines(t, causes, title):
    fig = go.Figure()
    for i, cause in enumerate(causes):
        part = t[t["cause"] == cause]
        color = CATEGORY_COLORS[i % len(CATEGORY_COLORS)]
        fig.add_trace(go.Scatter(x=part["hour"], y=part["share"], name=cause, mode="lines",
                                 line=dict(color=color, width=2),
                                 hovertemplate=cause + "<br>%{x}:00 - %{y:.1f}% of crashes<extra></extra>"))
    fig.update_xaxes(title="Hour of day", dtick=2)
    fig.update_yaxes(title="% of that hour's crashes with a known cause", rangemode="tozero")
    return style(fig, 380, title, legend=True)


# ------------------------------------------------------------------
# Who
# ------------------------------------------------------------------
def user_bars(t, y, title, y_title, color, fmt=",.0f"):
    """One color for the measure (orange injured, red killed); the road user is named on the axis."""
    fig = go.Figure(go.Bar(x=t["user"], y=t[y], marker_color=color,
                           marker_line_color=config.CARD, marker_line_width=2,
                           text=t[y], texttemplate="%{y:" + fmt + "}", textposition="outside",
                           textfont=dict(color=config.TEXT), cliponaxis=False,
                           hovertemplate="%{x}: %{y:" + fmt + "}<extra></extra>"))
    fig.update_yaxes(title=y_title, rangemode="tozero")
    return style(fig, 300, title)


def user_hour_lines(t, title):
    fig = go.Figure()
    for user, color in config.USER_COLORS.items():
        part = t[t["user"] == user]
        fig.add_trace(go.Scatter(x=part["hour"], y=part["share"], name=user, mode="lines",
                                 line=dict(color=color, width=2.2),
                                 hovertemplate=user + " %{x}:00 - %{y:.1f}%<extra></extra>"))
    fig.update_xaxes(title="Hour of day", dtick=2)
    fig.update_yaxes(title="% of the group's casualties", rangemode="tozero")
    return style(fig, 340, title, legend=True)