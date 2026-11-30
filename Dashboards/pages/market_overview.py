"""Page 1: Market Overview."""
import dash
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from dash import Input, Output, callback, html

import data_loader as dl
import theme as th

dash.register_page(__name__, path="/", name="Market Overview", order=0)

layout = th.page("overview", [
    th.page_header("Market Overview", "The whole dataset at a glance, plus how your selected stocks compare with the wider market."),
    html.Div([
        th.kpi("Stock symbols", f"{dl.N_SYMBOLS:,}", note="in the dataset"),
        th.kpi("Trading records", f"{dl.N_RECORDS:,}", note="after cleaning"),
        th.kpi("Date range", f"{dl.DATE_MIN:%d %b %Y} to {dl.DATE_MAX:%d %b %Y}", note=f"{dl.N_DATES:,} trading dates"),
        th.kpi("Avg closing price (selected)", "-", element_id="ov-avg-close", note="selected stocks, chosen dates"),
        th.kpi("Median stock return", "-", element_id="ov-median", note=f"{len(dl.ELIGIBLE)} eligible stocks, chosen dates"),
        th.kpi("Stocks that rose", "-", element_id="ov-breadth", note="share of eligible stocks, chosen dates"),
    ], className="kpi-row"),
    html.Div([th.graph("ov-index"), th.graph("ov-hist")], className="grid-2"),
    html.Div([th.graph("ov-buckets"), th.graph("ov-history")], className="grid-2"),
    th.footer(),
])


def _static_figs():
    b = dl.PRICE_BUCKETS
    f1 = go.Figure(go.Bar(x=b.index.astype(str), y=b.values, marker=dict(color=th.ACCENT["overview"], line=dict(color="rgba(255,255,255,0.35)", width=1)),
                          text=b.values, textposition="outside", textfont=dict(color=th.TEXT),
                          hovertemplate="%{x}: %{y} stocks<extra></extra>"))
    th.style(f1, "Stock symbol distribution by average closing price", legend=False)
    f1.update_yaxes(title="Number of stocks", range=[0, b.max() * 1.18])
    total = dl.N_FULL + dl.N_PARTIAL
    f2 = go.Figure(go.Pie(labels=[f"Full history: {dl.N_FULL} symbols ({dl.N_FULL / total * 100:.1f}%)",
                                  f"Partial history: {dl.N_PARTIAL} symbols ({dl.N_PARTIAL / total * 100:.1f}%)"],
                          values=[dl.N_FULL, dl.N_PARTIAL], hole=0.64, sort=False, direction="clockwise", rotation=0,
                          marker=dict(colors=[th.ACCENT["overview"], th.ACCENT["price"]], line=dict(color=th.BG, width=3)),
                          textinfo="none", hovertemplate="%{label}<extra></extra>", domain=dict(x=[0.2, 0.8], y=[0.0, 0.86])))
    th.style(f2, "History completeness across all symbols", legend=True)
    f2.update_layout(legend=dict(orientation="h", y=0.0, yanchor="top", x=0.5, xanchor="center"),
                     margin=dict(l=20, r=20, t=58, b=50))
    f2.add_annotation(text=f"<b>{total}</b><br>symbols", x=0.5, y=0.43, xref="paper", yref="paper", showarrow=False,
                      font=dict(size=22, color=th.TEXT))
    return f1, f2


_BUCKETS_FIG, _HISTORY_FIG = _static_figs()


@callback(Output("ov-avg-close", "children"), Output("ov-median", "children"), Output("ov-breadth", "children"),
          Output("ov-index", "figure"), Output("ov-hist", "figure"), Output("ov-buckets", "figure"), Output("ov-history", "figure"),
          Input("symbol-filter", "value"), Input("date-filter", "start_date"), Input("date-filter", "end_date"))
def update_overview(symbols, start, end):
    s, e = dl.parse_range(start, end)
    d = dl.subset(symbols or [], s, e)
    avg_close = f"${d['close'].mean():,.2f}" if len(d) else "-"

    closes = dl.CLOSES_ELIG.loc[s:e]
    if len(closes) < 2:
        return avg_close, "-", "-", th.empty_fig("Choose a wider date range"), th.empty_fig("Choose a wider date range"), _BUCKETS_FIG, _HISTORY_FIG
    rets = (closes.iloc[-1] / closes.iloc[0] - 1) * 100
    median, breadth = f"{rets.median():+.1f}%", f"{(rets > 0).mean() * 100:.0f}%"

    # Market index (equal-weighted eligible stocks) against the selected stocks, rebased to 100
    r = dl.MKT_RET.loc[s:e]
    mkt = (1 + r / 100).cumprod()
    mkt = mkt / mkt.iloc[0] * 100
    fig = go.Figure()
    th.glow_line(fig, mkt.index, mkt.values, th.TEXT, "Market (equal-weighted)", width=3, dash="dash",
                 hover="%{x|%d %b %Y}: %{y:.1f}<extra>Market</extra>")
    sel = list(symbols or [])
    for sym in sel:
        g = dl.GROUPS[sym]
        g = g[(g.date >= s) & (g.date <= e)]
        if len(g):
            th.glow_line(fig, g.date, g.close / g.close.iloc[0] * 100, th.color_for(sym), sym, glow=len(sel) <= 6, width=1.6,
                         hover="%{x|%d %b %Y}: %{y:.1f}<extra>" + sym + "</extra>")
    th.style(fig, "Selected stocks against the market (indexed to 100)")
    fig.update_yaxes(title="Index (start = 100)")

    hist = go.Figure(go.Histogram(x=rets.values, nbinsx=45, marker=dict(color=th.ACCENT["overview"], line=dict(color=th.BG, width=1)),
                                  opacity=0.85, name="All eligible stocks", showlegend=False,
                                  hovertemplate="Return %{x:.0f}%: %{y} stocks<extra></extra>"))
    # Selected stocks: a line on the chart and a legend entry (no overlapping text labels)
    for sym in sel:
        if sym in rets.index:
            hist.add_vline(x=rets[sym], line=dict(color=th.color_for(sym), width=2))
            hist.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=th.color_for(sym), width=3),
                                      name=f"{sym} {rets[sym]:+.0f}%"))
    th.style(hist, "How all eligible stocks performed over the chosen dates", legend=bool(sel))
    hist.update_xaxes(title="Total return over the period (%)")
    hist.update_yaxes(title="Number of stocks")
    return avg_close, median, breadth, fig, hist, _BUCKETS_FIG, _HISTORY_FIG