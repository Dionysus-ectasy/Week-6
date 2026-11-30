"""Shared colours, Plotly styling and small UI helpers for the dashboard."""
import numpy as np
import plotly.graph_objects as go
from dash import dcc, html

BG, TEXT, MUTED = "#0B141B", "#F4F1EA", "#B9C4CC"
GRID, PLOT_BG, LINE = "rgba(255,255,255,0.10)", "rgba(6,12,18,0.38)", "rgba(255,255,255,0.22)"
GAIN, LOSS = "#3DDC97", "#FF6B6B"          # green always means price up, red always means price down
# One accent colour per page (kept away from green and red so those keep their meaning)
ACCENT = {"overview": "#7AB8F5", "price": "#F5B94A", "returns": "#E8D5A3", "volume": "#A5B4FC"}
STOCK_COLORS = {"AAPL": "#F5B94A", "MSFT": "#7AB8F5", "AMZN": "#F58FD0", "JPM": "#A5B4FC",
                "XOM": "#FFA98A", "JNJ": "#F4F1EA"}
EXTRA_PALETTE = ["#FFD28A", "#8FD3F4", "#F8B6E4", "#C3CCFF", "#FFC4AE", "#E8D5A3", "#9ED8E8", "#F7C6A3",
                 "#B8C6FF", "#F2B8C6", "#D9C6F2", "#A8D5E2", "#FFE2A8", "#C9D7F5", "#F5CDB0", "#B5E0F0",
                 "#E3C1F0", "#F0D9A0", "#9FC2F7", "#F9C9D4"]
FONT = "Inter, Segoe UI, Roboto, Arial, sans-serif"
FOOTNOTE = "Historical data 2014-2017. Prices are not verified as adjusted for corporate actions. Past performance does not predict future results."


def color_for(symbol):
    if symbol in STOCK_COLORS:
        return STOCK_COLORS[symbol]
    return EXTRA_PALETTE[sum(ord(ch) for ch in symbol) % len(EXTRA_PALETTE)]


def style(fig, title, height=380, legend=True):
    fig.update_layout(
        template="plotly_dark", height=height,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor=PLOT_BG,
        font=dict(color=TEXT, family=FONT, size=13),
        title=dict(text=title, x=0.01, xanchor="left", y=0.97, yanchor="top", font=dict(size=16, color=TEXT)),
        margin=dict(l=60, r=24, t=92 if legend else 58, b=44),
        hoverlabel=dict(bgcolor=BG, font=dict(color=TEXT)),
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.0, xanchor="left", x=0, font=dict(color=MUTED, size=12)),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=MUTED))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=LINE, tickfont=dict(color=MUTED))
    return fig


def empty_fig(message="Select at least one stock in the sidebar", height=380):
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(size=16, color=MUTED), xref="paper", yref="paper", x=0.5, y=0.5)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return style(fig, "", height=height, legend=False)


def glow_line(fig, x, y, color, name, glow=True, width=2, row=None, col=None, hover=None, dash=None):
    """Add a line with a soft neon glow (two faint wide lines underneath)."""
    kw = {} if row is None else dict(row=row, col=col)
    if glow:
        for w, a in ((10, 0.06), (5, 0.12)):
            fig.add_trace(go.Scatter(x=x, y=y, mode="lines", line=dict(color=color, width=w), opacity=a,
                                     hoverinfo="skip", showlegend=False, legendgroup=name), **kw)
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name=name, legendgroup=name,
                             line=dict(color=color, width=width, dash=dash), hovertemplate=hover), **kw)


def kpi(title, value, element_id=None, note=None):
    value_props = {"className": "kpi-value"}
    if element_id:
        value_props["id"] = element_id
    children = [html.Div(title, className="kpi-title"), html.Div(value, **value_props)]
    if note:
        children.append(html.Div(note, className="kpi-note"))
    return html.Div(children, className="kpi")


def graph(element_id, height=380):
    return html.Div(dcc.Graph(id=element_id, config={"displaylogo": False, "responsive": True},
                              style={"height": f"{height}px"}), className="panel")


def make_table(df, formats=None):
    formats = formats or {}
    head = html.Thead(html.Tr([html.Th(c) for c in df.columns]))
    body = []
    for _, row in df.iterrows():
        cells = []
        for c in df.columns:
            v = row[c]
            cells.append(html.Td(formats[c](v) if c in formats and v == v else ("" if v != v else str(v))))
        body.append(html.Tr(cells))
    return html.Table([head, html.Tbody(body)], className="data-table")


def page(slug, children):
    """Wraps a page so its accent colour applies to KPI cards, headings and controls."""
    return html.Div(children, className=f"page page-{slug}", style={"--accent": ACCENT[slug]})


def page_header(title, subtitle):
    return html.Div([html.H1(title), html.P(subtitle)], className="page-header")


def footer():
    return html.Div(FOOTNOTE, className="footnote")