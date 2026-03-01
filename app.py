import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def load_and_clean_data():
    df = pd.read_csv("MTG-OTJ-draft-card-ratings-2024-05-25.csv")
    df.columns = df.columns.str.strip()

    wr_metrics = ["GP WR", "OH WR", "GD WR", "GIH WR", "GNS WR"]
    count_mapping = {
        "GP WR": "# GP",
        "OH WR": "# OH",
        "GD WR": "# GD",
        "GIH WR": "# GIH",
        "GNS WR": "# GNS",
    }

    for col in wr_metrics:
        if col in df.columns:
            df[col] = df[col].astype(str).str.replace("%", "").replace("nan", "0")
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["Color"] = df["Color"].fillna("Colorless")
    return df, wr_metrics, count_mapping


df, wr_metrics, count_mapping = load_and_clean_data()

wr_descriptions = {
    "GP WR": "อัตราการชนะเมื่อมีชื่อการ์ดใน Deck",
    "OH WR": "อัตราการชนะเมื่ออยู่บนมือเริ่มแรก",
    "GD WR": "อัตราการชนะเมื่อจั่วได้ระหว่างเกม",
    "GIH WR": "อัตราการชนะเมื่อเห็นบนมือ (แม่นยำที่สุด)",
    "GNS WR": "อัตราการชนะเมื่ออยู่ใน Deck แต่ไม่ถูกจั่วขึ้นมา",
}

app = dash.Dash(__name__)

app.layout = html.Div(
    style={"fontFamily": "Sarabun, sans-serif", "padding": "20px"},
    children=[
        html.H1(
            "MTG OTJ: Win Rate vs Game Count Analysis", style={"textAlign": "center"}
        ),
        # ส่วน Filter
        html.Div(
            [
                html.Div(
                    [
                        html.Label(
                            "1. เลือกประเภท Win Rate:", style={"fontWeight": "bold"}
                        ),
                        dcc.Dropdown(
                            id="wr-type-dropdown",
                            options=[{"label": i, "value": i} for i in wr_metrics],
                            value="GIH WR",
                            clearable=False,
                        ),
                        html.Div(
                            id="wr-description-box",
                            style={
                                "marginTop": "10px",
                                "padding": "10px",
                                "backgroundColor": "#e8f4f8",
                                "borderLeft": "5px solid #2980b9",
                            },
                        ),
                    ],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "padding": "10px",
                    },
                ),
                html.Div(
                    [
                        html.Label("2. เลือกระดับความหายาก (Rarity):"),
                        dcc.Dropdown(
                            id="rarity-dropdown",
                            options=[
                                {"label": i, "value": i} for i in df["Rarity"].unique()
                            ],
                            value=df["Rarity"].unique().tolist(),
                            multi=True,
                        ),
                    ],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "padding": "10px",
                    },
                ),
                html.Div(
                    [
                        html.Label("3. เลือกสีการ์ด (Color):"),
                        dcc.Checklist(
                            id="color-checklist",
                            options=[
                                {"label": i, "value": i} for i in df["Color"].unique()
                            ],
                            value=df["Color"].unique().tolist(),
                            inline=True,
                        ),
                    ],
                    style={
                        "width": "30%",
                        "display": "inline-block",
                        "padding": "10px",
                    },
                ),
            ],
            style={
                "backgroundColor": "#f9f9f9",
                "padding": "15px",
                "borderRadius": "10px",
            },
        ),
        # กราฟเปรียบเทียบ Win Rate vs ตาที่เล่น (ตัวชี้วัดความแม่นยำ)
        html.Div(
            [
                dcc.Graph(id="sample-size-plot"),
            ],
            style={"padding": "20px 0"},
        ),
        html.Div(
            [
                html.Div(
                    [dcc.Graph(id="bar-chart")],
                    style={"width": "49%", "display": "inline-block"},
                ),
                html.Div(
                    [dcc.Graph(id="box-plot")],
                    style={"width": "49%", "display": "inline-block", "float": "right"},
                ),
            ]
        ),
    ],
)

@app.callback(
    [
        Output("sample-size-plot", "figure"),
        Output("bar-chart", "figure"),
        Output("box-plot", "figure"),
        Output("wr-description-box", "children"),
    ],
    [
        Input("wr-type-dropdown", "value"),
        Input("rarity-dropdown", "value"),
        Input("color-checklist", "value"),
    ],
)