"""
app.py — Tax-Loss Harvesting Dashboard
======================================
A Plotly Dash application that helps financial advisors identify
tax-loss harvesting opportunities across a direct-indexing portfolio.

Run:
    python app.py
Then open http://127.0.0.1:8050 in your browser.
"""

import dash
from dash import dcc, html, dash_table, Input, Output, callback
import plotly.graph_objects as go
import pandas as pd

from data.portfolio import load_portfolio, summary_stats, filter_portfolio

# ---------------------------------------------------------------------------
# Colour constants (matches Vanguard-style professional palette)
# ---------------------------------------------------------------------------
HARVEST_COLOR = "#A32D2D"   # red   — loss / harvest
WATCH_COLOR   = "#BA7517"   # amber — watch
HOLD_COLOR    = "#3B6D11"   # green — profitable
BLUE_COLOR    = "#185FA5"   # blue  — tax savings / info
BG_COLOR      = "#F8F9FA"
CARD_BG       = "#FFFFFF"
BORDER        = "#E2E4E9"
TEXT_PRIMARY  = "#1A1A2E"
TEXT_MUTED    = "#6B7280"

ACTION_COLORS = {"harvest": HARVEST_COLOR, "watch": WATCH_COLOR, "hold": HOLD_COLOR}

# ---------------------------------------------------------------------------
# App initialisation
# ---------------------------------------------------------------------------
app = dash.Dash(
    __name__,
    title="Tax-Loss Harvesting Dashboard",
    suppress_callback_exceptions=True,
)
server = app.server   # expose Flask server for deployment (e.g. gunicorn)

# ---------------------------------------------------------------------------
# Reusable component helpers
# ---------------------------------------------------------------------------

def metric_card(card_id: str, label: str, color: str = TEXT_PRIMARY):
    """A summary KPI card with a dynamic value placeholder."""
    return html.Div(
        [
            html.P(label, style={"fontSize": "12px", "color": TEXT_MUTED, "marginBottom": "6px"}),
            html.P(id=card_id, style={"fontSize": "24px", "fontWeight": "600", "color": color, "margin": 0}),
        ],
        style={
            "background": CARD_BG,
            "border": f"1px solid {BORDER}",
            "borderRadius": "10px",
            "padding": "16px 20px",
            "flex": "1",
            "minWidth": "160px",
        },
    )


def section_title(text: str):
    return html.P(
        text,
        style={
            "fontSize": "11px",
            "fontWeight": "600",
            "letterSpacing": "0.07em",
            "color": TEXT_MUTED,
            "textTransform": "uppercase",
            "marginBottom": "10px",
        },
    )


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------
app.layout = html.Div(
    style={"fontFamily": "'Inter', 'Segoe UI', sans-serif", "background": BG_COLOR, "minHeight": "100vh", "padding": "24px"},
    children=[

        # ── Header ──────────────────────────────────────────────────────────
        html.Div(
            [
                html.H1("Tax-Loss Harvesting Dashboard",
                        style={"fontSize": "22px", "fontWeight": "600", "color": TEXT_PRIMARY, "margin": 0}),
                html.P("Direct Indexing · Portfolio Analysis · As of March 17, 2026",
                       style={"fontSize": "13px", "color": TEXT_MUTED, "marginTop": "4px"}),
            ],
            style={"marginBottom": "24px"},
        ),

        # ── Controls ────────────────────────────────────────────────────────
        html.Div(
            [
                html.Div(
                    [
                        html.Label("View", style={"fontSize": "13px", "color": TEXT_MUTED, "marginBottom": "6px", "display": "block"}),
                        dcc.Dropdown(
                            id="view-dropdown",
                            options=[
                                {"label": "All positions",      "value": "all"},
                                {"label": "Harvest candidates", "value": "harvest"},
                                {"label": "Losses only",        "value": "losses"},
                            ],
                            value="all",
                            clearable=False,
                            style={"width": "200px", "fontSize": "13px"},
                        ),
                    ],
                ),
                html.Div(
                    [
                        html.Label(
                            [
                                "Tax rate: ",
                                html.Span(id="tax-rate-display", style={"fontWeight": "600", "color": TEXT_PRIMARY}),
                            ],
                            style={"fontSize": "13px", "color": TEXT_MUTED, "marginBottom": "6px", "display": "block"},
                        ),
                        dcc.Slider(
                            id="tax-rate-slider",
                            min=10, max=45, step=1, value=32,
                            marks={10: "10%", 20: "20%", 30: "30%", 40: "40%", 45: "45%"},
                            tooltip={"always_visible": False},
                            updatemode="drag",
                        ),
                    ],
                    style={"flex": "1", "maxWidth": "400px", "marginLeft": "32px"},
                ),
            ],
            style={"display": "flex", "alignItems": "flex-end", "marginBottom": "24px", "flexWrap": "wrap", "gap": "16px"},
        ),

        # ── KPI metric cards ─────────────────────────────────────────────────
        html.Div(
            [
                metric_card("kpi-total-value",    "Portfolio value"),
                metric_card("kpi-total-gl",       "Total unrealized G/L"),
                metric_card("kpi-harvestable",     "Harvestable losses",  HARVEST_COLOR),
                metric_card("kpi-tax-savings",     "Est. tax savings",    BLUE_COLOR),
            ],
            style={"display": "flex", "gap": "12px", "marginBottom": "24px", "flexWrap": "wrap"},
        ),

        # ── Charts row ──────────────────────────────────────────────────────
        html.Div(
            [
                # Bar chart
                html.Div(
                    [
                        section_title("Unrealised gain / loss by position"),
                        dcc.Graph(id="bar-chart", config={"displayModeBar": False}),
                    ],
                    style={
                        "background": CARD_BG, "border": f"1px solid {BORDER}",
                        "borderRadius": "10px", "padding": "16px 20px", "flex": "3",
                    },
                ),
                # Pie chart
                html.Div(
                    [
                        section_title("Action breakdown"),
                        dcc.Graph(id="pie-chart", config={"displayModeBar": False}),
                    ],
                    style={
                        "background": CARD_BG, "border": f"1px solid {BORDER}",
                        "borderRadius": "10px", "padding": "16px 20px", "flex": "1", "minWidth": "220px",
                    },
                ),
            ],
            style={"display": "flex", "gap": "16px", "marginBottom": "24px", "flexWrap": "wrap"},
        ),

        # ── Data table ──────────────────────────────────────────────────────
        html.Div(
            [
                section_title("Portfolio positions"),
                html.Div(id="data-table-container"),
            ],
            style={
                "background": CARD_BG, "border": f"1px solid {BORDER}",
                "borderRadius": "10px", "padding": "16px 20px",
            },
        ),

        # ── Footer note ─────────────────────────────────────────────────────
        html.P(
            "⚠  This dashboard uses simulated prices for demonstration purposes only. "
            "Not investment advice. Consult a qualified tax professional before harvesting losses.",
            style={"fontSize": "11px", "color": TEXT_MUTED, "marginTop": "20px", "textAlign": "center"},
        ),
    ],
)

# ---------------------------------------------------------------------------
# Callbacks
# ---------------------------------------------------------------------------

@callback(
    Output("tax-rate-display", "children"),
    Input("tax-rate-slider", "value"),
)
def update_tax_label(tax_rate):
    return f"{tax_rate}%"


@callback(
    Output("kpi-total-value",  "children"),
    Output("kpi-total-gl",     "children"),
    Output("kpi-harvestable",  "children"),
    Output("kpi-tax-savings",  "children"),
    Output("bar-chart",        "figure"),
    Output("pie-chart",        "figure"),
    Output("data-table-container", "children"),
    Input("view-dropdown",     "value"),
    Input("tax-rate-slider",   "value"),
)
def update_dashboard(view, tax_rate_pct):
    df_full   = load_portfolio()
    tax_rate  = tax_rate_pct / 100
    stats     = summary_stats(df_full, tax_rate)
    df        = filter_portfolio(df_full, view)

    # ── KPI formatting ──────────────────────────────────────────────────────
    def fmt_currency(v):
        sign = "-" if v < 0 else ""
        return f"{sign}${abs(v):,.0f}"

    kpi_value     = f"${stats['total_value']:,.0f}"
    kpi_gl        = fmt_currency(stats["total_gl"])
    kpi_harvest   = fmt_currency(stats["harvestable_loss"])
    kpi_savings   = f"${stats['tax_savings']:,.0f}"

    # ── Bar chart ────────────────────────────────────────────────────────────
    bar_colors = [ACTION_COLORS[a] for a in df["action"]]
    bar_fig = go.Figure(
        go.Bar(
            x=df["ticker"],
            y=df["unrealized_gl"].round(2),
            marker_color=bar_colors,
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Unrealised G/L: %{y:$,.0f}<br>"
                "<extra></extra>"
            ),
        )
    )
    bar_fig.add_hline(y=0, line_color=BORDER, line_width=1)
    bar_fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        plot_bgcolor="white",
        paper_bgcolor="white",
        height=260,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=TEXT_PRIMARY),
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(
            showgrid=True,
            gridcolor="#F0F0F0",
            zeroline=False,
            tickformat="$,.0f",
        ),
    )

    # ── Pie chart ────────────────────────────────────────────────────────────
    counts  = [stats["n_harvest"], stats["n_watch"], stats["n_hold"]]
    labels  = ["Harvest", "Watch", "Hold"]
    colors  = [HARVEST_COLOR, WATCH_COLOR, HOLD_COLOR]
    pie_fig = go.Figure(
        go.Pie(
            labels=labels,
            values=counts,
            marker=dict(colors=colors),
            hole=0.5,
            textinfo="label+percent",
            hovertemplate="%{label}: %{value} positions<extra></extra>",
        )
    )
    pie_fig.update_layout(
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="white",
        height=260,
        showlegend=False,
        font=dict(family="Inter, Segoe UI, sans-serif", size=12, color=TEXT_PRIMARY),
    )

    # ── Data table ───────────────────────────────────────────────────────────
    display_df = df[[
        "ticker", "name", "shares", "cost_basis", "current_price",
        "market_value", "unrealized_gl", "gl_pct", "action",
    ]].copy()

    display_df.columns = [
        "Ticker", "Name", "Shares", "Cost Basis ($)",
        "Current Price ($)", "Market Value ($)", "Unr. G/L ($)", "Unr. G/L (%)", "Action",
    ]
    for col in ["Cost Basis ($)", "Current Price ($)", "Market Value ($)", "Unr. G/L ($)"]:
        display_df[col] = display_df[col].map(lambda v: f"{v:,.2f}")
    display_df["Unr. G/L (%)"] = display_df["Unr. G/L (%)"].map(lambda v: f"{v:+.1f}%")

    table = dash_table.DataTable(
        data=display_df.to_dict("records"),
        columns=[{"name": c, "id": c} for c in display_df.columns],
        style_table={"overflowX": "auto"},
        style_header={
            "backgroundColor": BG_COLOR,
            "fontWeight": "600",
            "fontSize": "11px",
            "color": TEXT_MUTED,
            "textTransform": "uppercase",
            "letterSpacing": "0.05em",
            "border": f"1px solid {BORDER}",
            "padding": "10px 12px",
        },
        style_cell={
            "fontSize": "13px",
            "padding": "10px 12px",
            "border": f"1px solid {BORDER}",
            "fontFamily": "Inter, Segoe UI, sans-serif",
            "color": TEXT_PRIMARY,
            "backgroundColor": CARD_BG,
        },
        style_data_conditional=[
            {
                "if": {"filter_query": '{Action} = "harvest"', "column_id": "Action"},
                "color": HARVEST_COLOR, "fontWeight": "600",
            },
            {
                "if": {"filter_query": '{Action} = "watch"', "column_id": "Action"},
                "color": WATCH_COLOR, "fontWeight": "600",
            },
            {
                "if": {"filter_query": '{Action} = "hold"', "column_id": "Action"},
                "color": HOLD_COLOR, "fontWeight": "600",
            },
            {
                "if": {"filter_query": '{Unr. G/L ($)} contains "-"'},
                "color": HARVEST_COLOR,
            },
            {"if": {"row_index": "odd"}, "backgroundColor": "#FAFAFA"},
        ],
        page_size=12,
        sort_action="native",
        filter_action="native",
    )

    return kpi_value, kpi_gl, kpi_harvest, kpi_savings, bar_fig, pie_fig, table


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
