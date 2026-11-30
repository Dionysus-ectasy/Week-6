"""Page 3: Returns and Volatility."""
import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, State, callback, dcc, html

import data_loader as dl
import theme as th

dash.register_page(__name__, path="/returns-volatility", name="Returns & Volatility", order=2)

layout = th.page("returns", [
    th.page_header("Returns and Volatility", "Daily percentage returns, average returns, return distribution and historical volatility."),
    html.Div([
        html.Div([html.Label("Focus stock (daily returns chart)"), dcc.Dropdown(id="rv-focus", clearable=False)], className="ctl"),
        html.Div([html.Label("Rolling volatility window (trading days)"),
                  dcc.Slider(id="rv-window", min=10, max=90, step=None, value=30,
                             marks={10: "10", 20: "20", 30: "30", 60: "60", 90: "90"})], className="ctl wide"),
    ], className="controls"),
    th.graph("rv-daily", 360),
    html.Div([th.graph("rv-avg", 360), th.graph("rv-vol", 360)], className="grid-2"),
    th.graph("rv-dist", 420),
    th.graph("rv-roll", 420),
    html.Div(id="rv-table"),
    th.footer(),
])


@callback(Output("rv-focus", "options"), Output("rv-focus", "value"),
          Input("symbol-filter", "value"), State("rv-focus", "value"))
def focus_options(symbols, current):
    symbols = symbols or []
    value = current if current in symbols else (symbols[0] if symbols else None)
    return [{"label": s, "value": s} for s in symbols], value


@callback(Output("rv-daily", "figure"), Output("rv-avg", "figure"), Output("rv-vol", "figure"), Output("rv-dist", "figure"),
          Output("rv-roll", "figure"), Output("rv-table", "children"),
          Input("symbol-filter", "value"), Input("date-filter", "start_date"), Input("date-filter", "end_date"),
          Input("rv-focus", "value"), Input("rv-window", "value"))
def update_returns(symbols, start, end, focus, window):
    symbols = symbols or []
    s, e = dl.parse_range(start, end)
    d = dl.subset(symbols, s, e)
    if d.empty:
        em = th.empty_fig("Select at least one stock and a date range with data", 360)
        return em, em, em, em, em, ""
    present = [x for x in symbols if (d.symbol == x).any()]
    stats = []
    for sym in present:
        g = d[d.symbol == sym]
        r = g.daily_return_pct.dropna()
        stats.append({"Stock": sym, "Return in range": (g.close.iloc[-1] / g.close.iloc[0] - 1) * 100,
                      "Avg daily return": r.mean(), "Daily volatility": r.std(), "Annualised volatility": r.std() * np.sqrt(252),
                      "Return per unit risk": r.mean() / r.std() if r.std() else np.nan,
                      "Best day": r.max(), "Worst day": r.min()})
    st = pd.DataFrame(stats)

    # 1. Daily returns for the focus stock
    focus = focus if focus in present else present[0]
    f = d[d.symbol == focus]
    fig1 = go.Figure(go.Bar(x=f.date, y=f.daily_return_pct, marker=dict(color=np.where(f.daily_return_pct.fillna(0) >= 0, th.GAIN, th.LOSS), line=dict(color=np.where(f.daily_return_pct.fillna(0) >= 0, th.GAIN, th.LOSS), width=1)),
                            hovertemplate="%{x|%d %b %Y}: %{y:+.2f}%<extra></extra>", name="Daily return"))
    th.style(fig1, f"{focus}: daily percentage returns", height=360, legend=False)
    fig1.update_yaxes(title="Daily return (%)")

    # 2 and 3. Average return and volatility per stock
    colors = [th.color_for(x) for x in st.Stock]
    fig2 = go.Figure(go.Bar(x=st.Stock, y=st["Avg daily return"], marker=dict(color=colors, line=dict(color=th.BG, width=1)),
                            text=[f"{v:+.3f}%" for v in st["Avg daily return"]], textposition="outside", textfont=dict(color=th.TEXT, size=11),
                            hovertemplate="%{x}: %{y:+.3f}%<extra></extra>"))
    th.style(fig2, "Average daily return", height=360, legend=False)
    fig2.update_yaxes(title="Average daily return (%)")
    fig2.update_traces(cliponaxis=False)
    fig3 = go.Figure(go.Bar(x=st.Stock, y=st["Annualised volatility"], marker=dict(color=colors, line=dict(color=th.BG, width=1)),
                            text=[f"{v:.1f}%" for v in st["Annualised volatility"]], textposition="outside", textfont=dict(color=th.TEXT, size=11),
                            hovertemplate="%{x}: %{y:.1f}%<extra></extra>"))
    th.style(fig3, "Historical volatility (annualised)", height=360, legend=False)
    fig3.update_yaxes(title="Std. dev. of daily returns x sqrt(252) (%)", range=[0, st["Annualised volatility"].max() * 1.2])
    fig3.update_traces(cliponaxis=False)

    # 4. Return distribution
    fig4 = go.Figure()
    for sym in present:
        r = d[d.symbol == sym].daily_return_pct.dropna()
        c = th.color_for(sym)
        fig4.add_trace(go.Box(y=r, name=sym, marker=dict(color=c), line=dict(color=c), fillcolor="rgba(255,255,255,0.06)",
                              boxpoints=False, boxmean=True))
    th.style(fig4, "Distribution of daily returns (box = middle 50% of days, dashed line = mean)", height=420, legend=False)
    fig4.update_yaxes(title="Daily return (%)")

    # 5. Rolling volatility (computed on full history, then cropped to the chosen dates)
    fig5 = go.Figure()
    glow = len(present) <= 6
    for sym in present:
        g = dl.GROUPS[sym]
        roll = g.set_index("date").daily_return_pct.rolling(window).std() * np.sqrt(252)
        roll = roll.loc[s:e].dropna()
        if len(roll):
            th.glow_line(fig5, roll.index, roll.values, th.color_for(sym), sym, glow=glow, width=1.5,
                         hover="%{x|%d %b %Y}: %{y:.1f}%<extra>" + sym + "</extra>")
    th.style(fig5, f"{window}-day rolling volatility (annualised)", height=420)
    fig5.update_yaxes(title="Annualised volatility (%)")

    # 6. Comparison table
    pct = lambda v: f"{v:+.2f}%"
    fmt = {"Return in range": lambda v: f"{v:+.1f}%", "Avg daily return": lambda v: f"{v:+.3f}%", "Daily volatility": lambda v: f"{v:.2f}%",
           "Annualised volatility": lambda v: f"{v:.1f}%", "Return per unit risk": lambda v: f"{v:.3f}", "Best day": pct, "Worst day": pct}
    table = html.Div([html.Div("Return and risk comparison (chosen dates)", className="table-title"), th.make_table(st, fmt)], className="table-wrap")
    return fig1, fig2, fig3, fig4, fig5, table