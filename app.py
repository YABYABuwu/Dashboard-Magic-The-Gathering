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
    df["IWD"] = df["IWD"].astype(str).str.replace("pp", "")
    df["IWD"] = pd.to_numeric(df["IWD"], errors="coerce").fillna(0)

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
        # ส่วนค้นหาการ์ดรายใบ (ฟีเจอร์ใหม่!)
        html.Div(
            [
                html.Label(
                    "🔍 ค้นหาการ์ดที่ต้องการดูรายละเอียด:",
                    style={"fontWeight": "bold", "fontSize": "18px"},
                ),
                dcc.Dropdown(
                    id="card-search-dropdown",
                    options=[
                        {"label": name, "value": name}
                        for name in df["Name"].sort_values()
                    ],
                    placeholder="พิมพ์ชื่อการ์ด...",
                    style={"marginTop": "10px"},
                ),
                html.Div(id="card-detail-display", style={"marginTop": "15px"}),
            ],
            style={
                "padding": "20px",
                "backgroundColor": "white",
                "borderRadius": "10px",
                "marginBottom": "20px",
                "boxShadow": "0px 4px 6px rgba(0,0,0,0.1)",
            },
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
                    [dcc.Graph(id="iwd-bar-chart")],
                    style={"width": "49%", "display": "inline-block", "float": "right"},
                ),
            ]
        ),
        html.Div([dcc.Graph(id="box-plot")], style={"marginTop": "20px"}),
    ],
)


@app.callback(
    [
        Output("card-detail-display", "children"),
        Output("sample-size-plot", "figure"),
        Output("bar-chart", "figure"),
        Output("box-plot", "figure"),
        Output("wr-description-box", "children"),
        Output("color-pie-chart", "figure"),
        Output("iwd-bar-chart", "figure"),
    ],
    [
        Input("card-search-dropdown", "value"),
        Input("wr-type-dropdown", "value"),
        Input("rarity-dropdown", "value"),
        Input("color-checklist", "value"),
    ],
)
def update_dashboard(searched_card, selected_wr, selected_rarity, selected_color):
    filtered_df = df[
        df["Rarity"].isin(selected_rarity) & df["Color"].isin(selected_color)
    ]

    # หาคอลัมน์ "จำนวนตา" ที่คู่กับ WR ที่เลือก
    count_col = count_mapping[selected_wr]
    card_info = html.Div("กรุณาเลือกหรือค้นหาชื่อการ์ดเพื่อดูข้อมูลรายใบ", style={"color": "gray"})
    if searched_card:
        card_data = df[df["Name"] == searched_card].iloc[0]
        card_info = html.Div(
            [
                html.H3(
                    f"📊 รายละเอียด: {card_data['Name']}",
                    style={"margin": "0", "color": "#2c3e50"},
                ),
                html.Div(
                    [
                        html.P(
                            f"Rarity: {card_data['Rarity']} | Color: {card_data['Color']}",
                            style={"display": "inline-block", "marginRight": "20px"},
                        ),
                        html.P(
                            f"Win Rate ({selected_wr}): {card_data[selected_wr]}%",
                            style={
                                "display": "inline-block",
                                "fontWeight": "bold",
                                "color": "#27ae60",
                            },
                        ),
                        html.P(
                            f"ความนิยม (ALSA): {card_data['ALSA']}",
                            style={"display": "inline-block", "marginLeft": "20px"},
                        ),
                    ]
                ),
            ],
            style={
                "padding": "15px",
                "border": "1px solid #ddd",
                "borderRadius": "5px",
                "backgroundColor": "#f9f9f9",
            },
        )

    # 1. กราฟเปรียบเทียบ WR vs ตาที่เล่น (The "Reliability" Plot)
    fig_sample = px.scatter(
        filtered_df,
        x=count_col,
        y=selected_wr,
        color="Rarity",
        hover_name="Name",
        size=count_col,
        title=f"ความน่าเชื่อถือ: {selected_wr} เทียบกับ จำนวนครั้งที่พบ ({count_col})",
        labels={count_col: "จำนวนตาที่พบการ์ด (Sample Size)", selected_wr: "Win Rate (%)"},
    )
    if searched_card and searched_card in filtered_df["Name"].values:
        target = filtered_df[filtered_df["Name"] == searched_card]
        fig_sample.add_scatter(
            x=target[count_col],
            y=target[selected_wr],
            mode="markers",
            marker=dict(color="red", size=20, symbol="star"),
            name="Selected Card",
        )
    # เพิ่มเส้นค่าเฉลี่ย Win Rate
    avg_wr = filtered_df[selected_wr].mean()
    fig_sample.add_hline(
        y=avg_wr,
        line_dash="dash",
        annotation_text=f"Average {selected_wr}: {avg_wr:.2f}%",
    )

    # 2. Bar Chart
    top_10 = filtered_df.nlargest(10, selected_wr)
    fig_bar = px.bar(
        top_10,
        x=selected_wr,
        y="Name",
        orientation="h",
        title=f"Top 10 การ์ดที่ {selected_wr} สูงสุด",
        color=selected_wr,
    )
    fig_bar.update_layout(yaxis={"categoryorder": "total ascending"})

    # 3. Box Plot
    fig_box = px.box(
        filtered_df,
        x="Rarity",
        y=selected_wr,
        color="Rarity",
        title=f"การกระจายตัวของ {selected_wr}",
    )

    return card_info, fig_sample, fig_bar, fig_box, wr_descriptions[selected_wr]


if __name__ == "__main__":
    app.run(debug=True)
