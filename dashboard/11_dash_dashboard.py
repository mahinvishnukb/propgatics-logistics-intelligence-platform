import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, dash_table, Input, Output
import dash_bootstrap_components as dbc

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "propgatics_logistics.db"

conn = sqlite3.connect(DB_PATH)
shipments = pd.read_sql_query("SELECT * FROM shipments_enriched", conn)
incidents = pd.read_sql_query("SELECT * FROM incidents", conn)
conn.close()

shipments["shipment_date"] = pd.to_datetime(shipments["shipment_date"])

app = Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="Propgatics Dashboard"
)

PAGE_STYLE = {
    "backgroundColor": "#f4f7fb",
    "minHeight": "100vh",
    "padding": "28px",
    "fontFamily": "Inter, Arial, sans-serif"
}

HERO_STYLE = {
    "background": "linear-gradient(135deg, #ffffff, #dbeafe)",
    "border": "1px solid #cbd5e1",
    "borderRadius": "22px",
    "boxShadow": "0 10px 28px rgba(15, 23, 42, 0.10)"
}

CARD_STYLE = {
    "background": "linear-gradient(135deg, #ffffff, #eff6ff)",
    "border": "1px solid #cbd5e1",
    "borderRadius": "20px",
    "boxShadow": "0 8px 22px rgba(15, 23, 42, 0.10)",
    "minHeight": "155px"
}

GRAPH_CARD_STYLE = {
    "backgroundColor": "#ffffff",
    "border": "1px solid #dbe3ef",
    "borderRadius": "18px",
    "padding": "12px",
    "boxShadow": "0 8px 22px rgba(15, 23, 42, 0.08)"
}

app.layout = dbc.Container([
    html.Div([
        html.H1(
            "🚚 Propgatics",
            className="fw-bold",
            style={"color": "#2563eb", "fontSize": "58px", "marginBottom": "6px"}
        ),
        html.H5(
            "Logistics Intelligence Platform",
            style={"color": "#334155", "fontSize": "22px", "fontWeight": "600"}
        ),
        html.P(
            "Shipment Tracking • Delay Analytics • Carrier Performance • Incident Intelligence",
            style={"color": "#64748b", "fontSize": "16px"}
        )
    ], className="p-4 mb-4", style=HERO_STYLE),

    dbc.Row([
        dbc.Col([
            html.Label("Carrier", style={"fontWeight": "700", "color": "#334155"}),
            dcc.Dropdown(
                id="carrier-filter",
                options=[{"label": c, "value": c} for c in sorted(shipments["carrier"].unique())],
                value=sorted(shipments["carrier"].unique()),
                multi=True
            )
        ], md=3),

        dbc.Col([
            html.Label("Weather", style={"fontWeight": "700", "color": "#334155"}),
            dcc.Dropdown(
                id="weather-filter",
                options=[{"label": w, "value": w} for w in sorted(shipments["weather_condition"].unique())],
                value=sorted(shipments["weather_condition"].unique()),
                multi=True
            )
        ], md=3),

        dbc.Col([
            html.Label("Traffic", style={"fontWeight": "700", "color": "#334155"}),
            dcc.Dropdown(
                id="traffic-filter",
                options=[{"label": t, "value": t} for t in sorted(shipments["traffic_level"].unique())],
                value=sorted(shipments["traffic_level"].unique()),
                multi=True
            )
        ], md=3),

        dbc.Col([
            html.Label("Risk", style={"fontWeight": "700", "color": "#334155"}),
            dcc.Dropdown(
                id="risk-filter",
                options=[{"label": r, "value": r} for r in sorted(shipments["risk_category"].dropna().unique())],
                value=sorted(shipments["risk_category"].dropna().unique()),
                multi=True
            )
        ], md=3),
    ], className="mb-4"),

    dbc.Row(id="kpi-row", className="mb-4"),

    dbc.Tabs([
        dbc.Tab(label="Executive Overview", tab_id="overview"),
        dbc.Tab(label="Carrier Analytics", tab_id="carrier"),
        dbc.Tab(label="Risk Intelligence", tab_id="risk"),
        dbc.Tab(label="Incident Analytics", tab_id="incident"),
        dbc.Tab(label="Shipment Explorer", tab_id="records"),
    ], id="tabs", active_tab="overview"),

    html.Div(id="tab-content", className="mt-4")

], fluid=True, style=PAGE_STYLE)


def metric_card(title, value, note, md=2):
    return dbc.Col(
        dbc.Card([
            dbc.CardBody([
                html.Div(title, style={
                    "color": "#64748b",
                    "fontSize": "15px",
                    "fontWeight": "700",
                    "marginBottom": "8px"
                }),
                html.H3(value, style={
                    "color": "#0f172a",
                    "fontWeight": "900",
                    "fontSize": "34px",
                    "lineHeight": "1.15",
                    "whiteSpace": "normal",
                    "wordBreak": "break-word",
                    "overflowWrap": "break-word"
                }),
                html.Small(note, style={
                    "color": "#2563eb",
                    "fontWeight": "700"
                })
            ])
        ], style=CARD_STYLE),
        md=md
    )


def graph_card(graph):
    return html.Div(graph, style=GRAPH_CARD_STYLE)


@app.callback(
    Output("kpi-row", "children"),
    Output("tab-content", "children"),
    Input("carrier-filter", "value"),
    Input("weather-filter", "value"),
    Input("traffic-filter", "value"),
    Input("risk-filter", "value"),
    Input("tabs", "active_tab")
)
def update_dashboard(carriers, weather, traffic, risk, active_tab):
    df = shipments[
        shipments["carrier"].isin(carriers)
        & shipments["weather_condition"].isin(weather)
        & shipments["traffic_level"].isin(traffic)
        & shipments["risk_category"].isin(risk)
    ]

    total_shipments = len(df)
    on_time = round(df["on_time_delivery"].mean() * 100, 2) if total_shipments else 0
    delayed = round((df["delay_hours"] > 0).mean() * 100, 2) if total_shipments else 0
    avg_delay = round(df["delay_hours"].mean(), 2) if total_shipments else 0
    revenue = round(df["shipping_cost_cad"].sum(), 2)

    kpis = [
        metric_card("Total Shipments", f"{total_shipments:,}", "Filtered shipment volume", md=2),
        metric_card("On-Time Rate", f"{on_time}%", "Delivery performance", md=2),
        metric_card("Delayed Rate", f"{delayed}%", "Operational delay rate", md=2),
        metric_card("Avg Delay", f"{avg_delay} hrs", "Average delay hours", md=2),
        metric_card("Shipping Revenue", f"${revenue:,.0f}", "Total shipping revenue", md=4),
    ]

    if active_tab == "overview":
        perf = df["delivery_performance"].value_counts().reset_index()
        perf.columns = ["Performance", "Count"]

        daily = df.groupby("shipment_date").agg(
            shipments=("shipment_id", "count")
        ).reset_index()

        fig1 = px.pie(
            perf,
            names="Performance",
            values="Count",
            hole=0.5,
            title="Delivery Performance Mix",
            color_discrete_sequence=px.colors.qualitative.Set2,
            template="plotly_white"
        )

        fig2 = px.line(
            daily,
            x="shipment_date",
            y="shipments",
            title="Daily Shipment Volume",
            markers=True,
            template="plotly_white"
        )

        content = dbc.Row([
            dbc.Col(graph_card(dcc.Graph(figure=fig1)), md=6),
            dbc.Col(graph_card(dcc.Graph(figure=fig2)), md=6)
        ])

    elif active_tab == "carrier":
        carrier_df = df.groupby("carrier").agg(
            total_shipments=("shipment_id", "count"),
            on_time_rate=("on_time_delivery", lambda x: round(x.mean() * 100, 2)),
            avg_delay=("delay_hours", "mean"),
            avg_cost=("delivery_cost_cad", "mean"),
            avg_risk=("route_risk_score", "mean")
        ).reset_index()

        fig1 = px.bar(
            carrier_df,
            x="carrier",
            y="on_time_rate",
            color="on_time_rate",
            title="Carrier On-Time Delivery Rate",
            template="plotly_white",
            color_continuous_scale="Blues"
        )

        fig2 = px.scatter(
            carrier_df,
            x="avg_delay",
            y="avg_cost",
            size="total_shipments",
            color="carrier",
            title="Carrier Delay vs Cost Efficiency",
            template="plotly_white",
            hover_data=["avg_risk", "total_shipments"]
        )

        content = html.Div([
            dbc.Row([
                dbc.Col(graph_card(dcc.Graph(figure=fig1)), md=6),
                dbc.Col(graph_card(dcc.Graph(figure=fig2)), md=6)
            ]),
            html.Div([
                dash_table.DataTable(
                    data=carrier_df.round(2).to_dict("records"),
                    columns=[{"name": i, "id": i} for i in carrier_df.columns],
                    page_size=10,
                    style_table={"overflowX": "auto"},
                    style_cell={
                        "backgroundColor": "white",
                        "color": "#0f172a",
                        "fontSize": "12px",
                        "minWidth": "120px"
                    },
                    style_header={
                        "backgroundColor": "#dbeafe",
                        "color": "#0f172a",
                        "fontWeight": "bold"
                    }
                )
            ], style=GRAPH_CARD_STYLE)
        ])

    elif active_tab == "risk":
        risk_df = df["risk_category"].value_counts().reset_index()
        risk_df.columns = ["Risk Category", "Count"]

        weather_df = df.groupby("weather_condition").agg(
            avg_delay=("delay_hours", "mean"),
            avg_risk=("route_risk_score", "mean"),
            shipments=("shipment_id", "count")
        ).reset_index()

        fig1 = px.bar(
            risk_df,
            x="Risk Category",
            y="Count",
            color="Risk Category",
            title="Risk Category Distribution",
            template="plotly_white",
            color_discrete_sequence=px.colors.qualitative.Safe
        )

        fig2 = px.bar(
            weather_df,
            x="weather_condition",
            y="avg_risk",
            color="avg_delay",
            title="Weather Impact on Risk",
            template="plotly_white",
            color_continuous_scale="Turbo"
        )

        content = dbc.Row([
            dbc.Col(graph_card(dcc.Graph(figure=fig1)), md=6),
            dbc.Col(graph_card(dcc.Graph(figure=fig2)), md=6)
        ])

    elif active_tab == "incident":
        incident_type = incidents["incident_type"].value_counts().reset_index()
        incident_type.columns = ["Incident Type", "Count"]

        severity = incidents["severity_level"].value_counts().reset_index()
        severity.columns = ["Severity", "Count"]

        fig1 = px.bar(
            incident_type,
            x="Count",
            y="Incident Type",
            orientation="h",
            title="Incident Type Breakdown",
            template="plotly_white",
            color="Count",
            color_continuous_scale="Reds"
        )

        fig2 = px.pie(
            severity,
            names="Severity",
            values="Count",
            hole=0.45,
            title="Incident Severity Distribution",
            template="plotly_white",
            color_discrete_sequence=px.colors.sequential.Reds
        )

        content = dbc.Row([
            dbc.Col(graph_card(dcc.Graph(figure=fig1)), md=6),
            dbc.Col(graph_card(dcc.Graph(figure=fig2)), md=6)
        ])

    else:
        table_df = df.head(1000)

        content = html.Div([
            dash_table.DataTable(
                data=table_df.to_dict("records"),
                columns=[{"name": i, "id": i} for i in table_df.columns],
                page_size=15,
                filter_action="native",
                sort_action="native",
                style_table={"overflowX": "auto"},
                style_cell={
                    "backgroundColor": "white",
                    "color": "#0f172a",
                    "fontSize": "12px",
                    "minWidth": "120px"
                },
                style_header={
                    "backgroundColor": "#dbeafe",
                    "color": "#0f172a",
                    "fontWeight": "bold"
                }
            )
        ], style=GRAPH_CARD_STYLE)

    return kpis, content


if __name__ == "__main__":
    app.run(debug=True, port=8050)