"""Page 2: Stock Price Performance."""
import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, State, callback, dcc, html
from plotly.subplots import make_subplots

import data_loader as dl
import theme as th

dash.register_page(__name__, path="/price-performance", name="Price Performance", order=1)

layout = th.page("price", [
    th.page_header("Stock Price Performance", "Closing price trends, open/high/low/close detail, daily movements and moving averages."),
    html.Div([
        html.Div([html.Label("Price view"),
                  dcc.RadioItems(id="pp-mode", options=[{"label": " Price ($)", "value": "price"}, {"label": " Indexed to 100", "value": "index"}],
                                 value="index", inline=True, inputStyle={"marginLeft": "12px"})], className="ctl"),
        html.Div([html.Label("Focus stock (detail charts)"), dcc.Dropdown(id="pp-focus", clearable=False)], className="ctl"),
        html.Div([html.Label("Moving averages"),
                  dcc.Checklist(id="pp-ma", options=[{"label": " 20-day", "value": "ma_20"}, {"label": " 50-day", "value": "ma_50"}],
                                value=["ma_20", "ma_50"], inline=True, inputStyle={"marginLeft": "12px"})], className="ctl"),
    ], className="controls"),
    th.graph("pp-close", 420),
    th.graph("pp-candle", 480),
    th.graph("pp-moves", 460),
    html.Div(id="pp-table"),
    th.footer(),
])


@callback(Output("pp-focus", "options"), Output("pp-focus", "value"),
          Input("symbol-filter", "value"), State("pp-focus", "value"))
def focus_options(symbols, current):
    symbols = symbols or []
    value = current if current in symbols else (symbols[0] if symbols else None)
    return [{"label": s, "value": s} for s in symbols], value


@callback(Output("pp-close", "figure"), Output("pp-candle", "figure"), Output("pp-moves", "figure"), Output("pp-table", "children"),
          Input("symbol-filter", "value"), Input("date-filter", "start_date"), Input("date-filter", "end_date"),
          Input("pp-mode", "value"), Input("pp-focus", "value"), Input("pp-ma", "value"))
def update_price(symbols, start, end, mode, focus, mas):
    symbols = symbols or []
    d = dl.subset(symbols, start, end)
    if d.empty:
        e = th.empty_fig("Select at least one stock and a date range with data", 420)
        return e, e, e, ""
    glow = len(symbols) <= 6

    # 1. Closing price trends
    fig1 = go.Figure()
    for sym in symbols:
        g = d[d.symbol == sym]
        if g.empty:
            continue
        y = g.close / g.close.iloc[0] * 100 if mode == "index" else g.close
        th.glow_line(fig1, g.date, y, th.color_for(sym), sym, glow=glow, width=1.7,
                     hover="%{x|%d %b %Y}: %{y:,.2f}<extra>" + sym + "</extra>")
    th.style(fig1, "Closing price trends" + (" (indexed to 100 at the start of the range)" if mode == "index" else " ($)"), height=420)
    fig1.update_yaxes(title="Index (start = 100)" if mode == "index" else "Closing price ($)")

    # 2. Candlestick (open, high, low, close) with moving averages for the focus stock
    focus = focus if focus in symbols else symbols[0]
    f = d[d.symbol == focus]
    fig2 = go.Figure(go.Candlestick(x=f.date, open=f.open, high=f.high, low=f.low, close=f.close, name="OHLC",
                                    increasing=dict(line=dict(color=th.GAIN), fillcolor="rgba(61,220,151,.60)"),
                                    decreasing=dict(line=dict(color=th.LOSS), fillcolor="rgba(255,107,107,.60)")))
    if "ma_20" in (mas or []):
        fig2.add_trace(go.Scatter(x=f.date, y=f.ma_20, name="20-day average", mode="lines", line=dict(color=th.TEXT, width=1.4)))
    if "ma_50" in (mas or []):
        fig2.add_trace(go.Scatter(x=f.date, y=f.ma_50, name="50-day average", mode="lines", line=dict(color=th.ACCENT["price"], width=1.8, dash="dash")))
    th.style(fig2, f"{focus}: open, high, low and close with moving averages", height=480)
    fig2.update_layout(xaxis_rangeslider_visible=False)
    fig2.update_yaxes(title="Price ($)")

    # 3. Daily price movements (change and range)
    fig3 = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.58, 0.42], vertical_spacing=0.07,
                         subplot_titles=("Daily price change ($)", "Daily trading range: high minus low ($)"))
    chg = f.daily_change
    fig3.add_trace(go.Bar(x=f.date, y=chg, marker=dict(color=np.where(chg >= 0, th.GAIN, th.LOSS), line=dict(color=np.where(chg >= 0, th.GAIN, th.LOSS), width=1)), name="Daily change",
                          hovertemplate="%{x|%d %b %Y}: %{y:+.2f}<extra>Change</extra>"), row=1, col=1)
    th.glow_line(fig3, f.date, f.daily_range, th.ACCENT["price"], "Daily range", row=2, col=1, width=1.5,
                 hover="%{x|%d %b %Y}: %{y:.2f}<extra>Range</extra>")
    th.style(fig3, f"{focus}: daily price movements", height=460, legend=False)
    fig3.update_annotations(font=dict(color=th.MUTED, size=12))

    # 4. Summary table
    rows = []
    for sym in symbols:
        g = d[d.symbol == sym]
        if g.empty:
            continue
        rows.append({"Stock": sym, "Avg open": g.open.mean(), "Avg high": g.high.mean(), "Avg low": g.low.mean(), "Avg close": g.close.mean(),
                     "Highest close": g.close.max(), "Lowest close": g.close.min(),
                     "Avg daily range ($)": g.daily_range.mean(), "Avg range (% of close)": (g.daily_range / g.close * 100).mean()})
    t = pd.DataFrame(rows)
    money = lambda v: f"${v:,.2f}"
    fmt = {c: money for c in t.columns if c not in ("Stock", "Avg range (% of close)")}
    fmt["Avg range (% of close)"] = lambda v: f"{v:.2f}%"
    table = html.Div([html.Div("Open, high, low and close comparison (chosen dates)", className="table-title"), th.make_table(t, fmt)], className="table-wrap")
    return fig1, fig2, fig3, table