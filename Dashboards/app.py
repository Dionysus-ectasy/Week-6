"""S&P 500 Market Intelligence Dashboard (multi-page Dash app).

Run from this folder:   python app.py      then open  http://127.0.0.1:8050
"""
import dash
from dash import Dash, Input, Output, dcc, html

import data_loader as dl
import theme as th

app = Dash(__name__, use_pages=True, suppress_callback_exceptions=True,
           title="S&P 500 Market Intelligence")
server = app.server

DEFAULT_SYMBOLS = dl.SELECTED


def sidebar():
    return html.Div([
        html.Div([html.Div("S&P 500", className="brand-top"),
                  html.Div("Market Intelligence", className="brand-sub")], className="brand"),
        html.Div(id="nav", className="nav"),
        html.Div([
            html.Div("FILTERS", className="side-label"),
            html.Label("Stocks", htmlFor="symbol-filter"),
            dcc.Dropdown(id="symbol-filter", options=dl.OPTIONS, value=DEFAULT_SYMBOLS,
                         multi=True, clearable=True, placeholder="Choose stocks"),
            html.Div(id="selected-list", className="selected-list"),
            html.Label("Date range", htmlFor="date-filter", style={"marginTop": "14px"}),
            dcc.DatePickerRange(id="date-filter",
                                min_date_allowed=dl.DATE_MIN.date(), max_date_allowed=dl.DATE_MAX.date(),
                                start_date=dl.DATE_MIN.date(), end_date=dl.DATE_MAX.date(),
                                display_format="DD MMM YYYY", minimum_nights=0),
            html.Button("Reset filters", id="reset-btn", n_clicks=0, className="btn"),
            html.Div("The same filters apply on every page.", className="side-note"),
        ], className="filters"),
    ], className="sidebar")


app.layout = html.Div([
    dcc.Location(id="nav-url"),
    sidebar(),
    html.Div(dash.page_container, className="content"),
])


PAGE_SLUGS = ["overview", "price", "returns", "volume"]      # same order as the pages


@app.callback(Output("nav", "children"), Input("nav-url", "pathname"))
def build_nav(pathname):
    pages = sorted(dash.page_registry.values(), key=lambda p: p.get("order", 99))
    links = []
    for i, p in enumerate(pages):
        active = pathname == p["relative_path"] or (pathname in (None, "") and p["relative_path"] == "/")
        color = th.ACCENT[PAGE_SLUGS[i]]
        links.append(dcc.Link([html.Span(className="dot", style={"background": color}), p["name"]],
                              href=p["relative_path"], style={"--a": color},
                              className="nav-link active" if active else "nav-link"))
    return links


@app.callback(Output("selected-list", "children"), Input("symbol-filter", "value"))
def show_selected(symbols):
    if not symbols:
        return html.Span("No stocks selected", className="none")
    return [html.Span(s, className="chip", style={"color": th.color_for(s), "borderColor": th.color_for(s)}) for s in symbols]


@app.callback(Output("symbol-filter", "value"), Output("date-filter", "start_date"),
              Output("date-filter", "end_date"), Input("reset-btn", "n_clicks"), prevent_initial_call=True)
def reset_filters(_):
    return DEFAULT_SYMBOLS, dl.DATE_MIN.date(), dl.DATE_MAX.date()


if __name__ == "__main__":
    app.run(debug=False, port=8050)