"""Page 4: Trading Volume Analysis."""
import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, State, callback, dcc, html
from plotly.subplots import make_subplots

import data_loader as dl
import theme as th

dash.register_page(__name__, path="/volume-analysis", name="Trading Volume", order=3)

layout = th.page("volume", [
    th.page_header("Trading Volume Analysis", "Volume trends, average volume, highest and lowest volume days, and how volume relates to price movement."),
    html.Div([html.Div([html.Label("Focus stock (relationship charts)"), dcc.Dropdown(id="vo-focus", clearable=False)], className="ctl")], className="controls"),
    th.graph("vo-trend", 400),
    html.Div([th.graph("vo-avg", 380), html.Div(id="vo-table")], className="grid-2"),
    th.graph("vo-dual", 440),
    html.Div(id="vo-corr", className="corr"),
    th.graph("vo-scatter", 440),
    th.footer(),
])


@callback(Output("vo-focus", "options"), Output("vo-focus", "value"),
          Input("symbol-filter", "value"), State("vo-focus", "value"))
def focus_options(symbols, current):
    symbols = symbols or []
    value = current if current in symbols else (symbols[0] if symbols else None)
    return [{"label": s, "value": s} for s in symbols], value


@callback(Output("vo-trend", "figure"), Output("vo-avg", "figure"), Output("vo-table", "children"), Output("vo-dual", "figure"),
          Output("vo-corr", "children"), Output("vo-scatter", "figure"),
          Input("symbol-filter", "value"), Input("date-filter", "start_date"), Input("date-filter", "end_date"), Input("vo-focus", "value"))
def update_volume(symbols, start, end, focus):
    symbols = symbols or []
    d = dl.subset(symbols, start, end)
    if d.empty:
        em = th.empty_fig("Select at least one stock and a date range with data", 380)
        return em, em, "", em, "", em
    present = [x for x in symbols if (d.symbol == x).any()]
    glow = len(present) <= 6

    # 1. Monthly average volume trend
    fig1 = go.Figure()
    for sym in present:
        m = d[d.symbol == sym].set_index("date").volume.resample("MS").mean() / 1e6
        th.glow_line(fig1, m.index, m.values, th.color_for(sym), sym, glow=glow, width=1.7,
                     hover="%{x|%b %Y}: %{y:.1f}M<extra>" + sym + "</extra>")
    th.style(fig1, "Trading volume trend: monthly average daily volume (millions of shares)", height=400)
    fig1.update_yaxes(title="Millions of shares")

    # 2. Average daily volume
    av = d.groupby("symbol").volume.mean().reindex(present).sort_values(ascending=False) / 1e6
    fig2 = go.Figure(go.Bar(x=av.index, y=av.values, marker=dict(color=[th.color_for(x) for x in av.index], line=dict(color=th.BG, width=1)),
                            text=[f"{v:.1f}M" for v in av.values], textposition="outside", textfont=dict(color=th.TEXT, size=11),
                            hovertemplate="%{x}: %{y:.2f}M shares<extra></extra>"))
    th.style(fig2, "Average daily trading volume", height=380, legend=False)
    fig2.update_yaxes(title="Millions of shares", range=[0, av.max() * 1.2])
    fig2.update_traces(cliponaxis=False)

    # 3. Highest and lowest volume observations
    rows = []
    for sym in present:
        g = d[d.symbol == sym]
        hi, lo = g.loc[g.volume.idxmax()], g.loc[g.volume.idxmin()]
        rows.append({"Stock": sym, "Highest volume": f"{hi.volume / 1e6:,.1f}M", "On": f"{hi.date:%d %b %Y}",
                     "Lowest volume": f"{lo.volume / 1e6:,.2f}M", "Date": f"{lo.date:%d %b %Y}"})
    table = html.Div([html.Div("Highest and lowest volume days (chosen dates)", className="table-title"), th.make_table(pd.DataFrame(rows))], className="table-wrap")

    # 4. Focus stock: volume bars with the closing price line
    focus = focus if focus in present else present[0]
    f = d[d.symbol == focus]
    up = (f.daily_change.fillna(0) >= 0)
    fig4 = make_subplots(specs=[[{"secondary_y": True}]])
    fig4.add_trace(go.Bar(x=f.date, y=f.volume / 1e6, marker_color=np.where(up, "rgba(61,220,151,.80)", "rgba(255,107,107,.80)"),
                          name="Volume (M)", hovertemplate="%{x|%d %b %Y}: %{y:.1f}M<extra>Volume</extra>"), secondary_y=False)
    th.glow_line(fig4, f.date, f.close, th.ACCENT["volume"], "Closing price", width=1.6, hover="%{x|%d %b %Y}: $%{y:,.2f}<extra>Close</extra>")
    th.style(fig4, f"{focus}: daily volume (green = price rose, red = price fell) and closing price", height=440)
    fig4.update_yaxes(title_text="Volume (millions of shares)", secondary_y=False, gridcolor=th.GRID)
    fig4.update_yaxes(title_text="Closing price ($)", secondary_y=True, showgrid=False)
    # The glow_line traces were added without secondary_y, so move them to the price axis
    for tr in fig4.data:
        if isinstance(tr, go.Scatter):
            tr.update(yaxis="y2")

    # 5. Volume against price movement (scatter with trend line)
    g = f.dropna(subset=["daily_return_pct"])
    absr = g.daily_return_pct.abs()
    vm = g.volume / 1e6
    c_abs = np.corrcoef(vm, absr)[0, 1] if len(g) > 2 else np.nan
    c_sgn = np.corrcoef(vm, g.daily_return_pct)[0, 1] if len(g) > 2 else np.nan
    corr = html.Span([f"{focus}: correlation between volume and the size of the daily price move (absolute return) is ", html.B(f"{c_abs:+.2f}"),
                      "; between volume and the signed daily return it is ", html.B(f"{c_sgn:+.2f}"),
                      ". Correlation does not prove one causes the other."])
    fig6 = go.Figure(go.Scattergl(x=vm, y=g.daily_return_pct, mode="markers",
                                  marker=dict(size=6, color=np.where(g.daily_return_pct >= 0, th.GAIN, th.LOSS), opacity=0.7),
                                  hovertemplate="Volume %{x:.1f}M, return %{y:+.2f}%<extra></extra>", name="Trading days"))
    if len(g) > 2:
        k, b = np.polyfit(vm, absr, 1)
        xs = np.linspace(vm.min(), vm.max(), 50)
        fig6.add_trace(go.Scatter(x=xs, y=k * xs + b, mode="lines", name="Trend of absolute return", line=dict(color=th.ACCENT["volume"], width=2, dash="dash")))
    th.style(fig6, f"{focus}: volume against daily return (dashed line = trend in the size of moves)", height=440)
    fig6.update_xaxes(title="Daily volume (millions of shares)")
    fig6.update_yaxes(title="Daily return (%)")
    return fig1, fig2, table, fig4, corr, fig6