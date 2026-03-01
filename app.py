import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px


# --- 1. เตรียมข้อมูล ---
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

    # เพิ่มตรงนี้: Clean IWD (ตัด pp ออก)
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

# --- 2. หน้าจอ Dashboard (Layout) ---
app.layout = html.Div(
    style={
        "fontFamily": "Sarabun, sans-serif",
        "padding": "20px",
        "backgroundColor": "#f0f2f5",
    },
    children=[
        html.H1(
            "📊 MTG OTJ Pro Analytics Dashboard",
            style={"textAlign": "center", "color": "#1a2a6c"},
        ),
        # ส่วนค้นหา
        html.Div(
            [
                html.Label("🔍 ค้นหาการ์ดรายใบ:"),
                dcc.Dropdown(
                    id="card-search-dropdown",
                    options=[
                        {"label": n, "value": n} for n in df["Name"].sort_values()
                    ],
                    placeholder="พิมพ์ชื่อการ์ด...",
                ),
                html.Div(id="card-detail-display", style={"marginTop": "10px"}),
            ],
            style={
                "padding": "20px",
                "backgroundColor": "white",
                "borderRadius": "10px",
                "marginBottom": "20px",
            },
        ),
        # ส่วนตัวกรอง (Filters)
        html.Div(
            [
                html.Div(
                    [
                        html.Label("เลือก Win Rate Metric:"),
                        dcc.Dropdown(
                            id="wr-type-dropdown",
                            options=[{"label": i, "value": i} for i in wr_metrics],
                            value="GIH WR",
                            clearable=False,
                        ),
                        html.Div(
                            id="wr-description-box",
                            style={
                                "fontSize": "12px",
                                "marginTop": "5px",
                                "color": "#555",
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
                        html.Label("ระดับความหายาก (Rarity):"),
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
                        html.Label("สีการ์ด (Color):"),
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
                "backgroundColor": "white",
                "padding": "10px",
                "borderRadius": "10px",
                "display": "flex",
            },
        ),
        # แถวกราฟที่ 1: Reliability & Color Pie
        html.Div(
            [
                html.Div(
                    [dcc.Graph(id="sample-size-plot")],
                    style={"width": "65%", "display": "inline-block"},
                ),
                html.Div(
                    [dcc.Graph(id="color-pie-chart")],
                    style={"width": "35%", "display": "inline-block", "float": "right"},
                ),
            ],
            style={"marginTop": "20px"},
        ),
        # แถวกราฟที่ 2: Top 10 Win Rate & Top 10 IWD (Impact)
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
            ],
            style={"marginTop": "20px"},
        ),
        # แถวกราฟที่ 3: Box Plot (Distribution)
        html.Div([dcc.Graph(id="box-plot")], style={"marginTop": "20px"}),
    ],
)


# --- 3. ส่วนควบคุม (Callbacks) ---
@app.callback(
    [
        Output("card-detail-display", "children"),
        Output("sample-size-plot", "figure"),
        Output("color-pie-chart", "figure"),
        Output("bar-chart", "figure"),
        Output("iwd-bar-chart", "figure"),
        Output("box-plot", "figure"),
        Output("wr-description-box", "children"),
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
    count_col = count_mapping[selected_wr]

    # 1. ข้อมูลรายใบ
    card_info = "เลือกการ์ดเพื่อดูสถิติเจาะลึก"
    if searched_card:
        c = df[df["Name"] == searched_card].iloc[0]
        card_info = html.B(
            f"💎 {c['Name']} | {selected_wr}: {c[selected_wr]}% | IWD: {c['IWD']} | ALSA: {c['ALSA']}"
        )

    # 2. กราฟ Reliability (Scatter)
    fig_sample = px.scatter(
        filtered_df,
        x=count_col,
        y=selected_wr,
        color="Rarity",
        hover_name="Name",
        size=count_col,
        title=f"Reliability: {selected_wr} vs Sample Size",
    )
    if searched_card and searched_card in filtered_df["Name"].values:
        t = filtered_df[filtered_df["Name"] == searched_card]
        fig_sample.add_scatter(
            x=t[count_col],
            y=t[selected_wr],
            marker=dict(color="red", size=15, symbol="star"),
            name="Selected",
        )

    # 3. กราฟสัดส่วนสี (Pie) - กราฟที่เพิ่มใหม่!
    top_cards = filtered_df[filtered_df[selected_wr] > 54]  # กรองเฉพาะการ์ดที่เก่งๆ
    fig_pie = px.pie(
        top_cards, names="Color", title=f"สัดส่วนสีของการ์ดที่ {selected_wr} > 54%", hole=0.3
    )

    # 4. กราฟ Top 10 (Bar)
    fig_bar = px.bar(
        filtered_df.nlargest(10, selected_wr),
        x=selected_wr,
        y="Name",
        orientation="h",
        title=f"Top 10: {selected_wr}",
        color=selected_wr,
    )
    fig_bar.update_layout(yaxis={"categoryorder": "total ascending"})

    # 5. กราฟ Impact (IWD Bar) - กราฟที่เพิ่มใหม่!
    # --- ภายในฟังก์ชัน update_dashboard ---

    # 5. กราฟ Impact (IWD Bar) - แบบแนวตั้ง
    fig_iwd = px.bar(
        filtered_df.nlargest(15, "IWD"),
        x="Name",
        y="IWD",
        title="Top 15 Impact (IWD)",
        color="IWD",
        color_continuous_scale="Viridis",
    )

    # เพิ่มการตั้งค่าให้ชื่อการ์ดเอียง (Tick angle) เพื่อไม่ให้ชื่อเบียดกัน
    fig_iwd.update_layout(
        xaxis={
            "categoryorder": "total descending",
            "tickangle": 45,  # เอียงชื่อการ์ด 45 องศา
        },
        margin=dict(b=100),  # เพิ่มพื้นที่ด้านล่างสำหรับชื่อที่เอียง
    )  # --- ภายในฟังก์ชัน update_dashboard ---

    # 5. กราฟ Impact (IWD Bar) - แบบแนวตั้ง
    fig_iwd = px.bar(
        filtered_df.nlargest(15, "IWD"),
        x="Name",
        y="IWD",
        title="Top 15 Impact (IWD)",
        color="IWD",
        color_continuous_scale="Viridis",
    )

    # เพิ่มการตั้งค่าให้ชื่อการ์ดเอียง (Tick angle) เพื่อไม่ให้ชื่อเบียดกัน
    fig_iwd.update_layout(
        xaxis={
            "categoryorder": "total descending",
            "tickangle": 45,  # เอียงชื่อการ์ด 45 องศา
        },
        margin=dict(b=100),  # เพิ่มพื้นที่ด้านล่างสำหรับชื่อที่เอียง
    )

    # 6. กราฟ Distribution (Box)
    fig_box = px.box(
        filtered_df,
        x="Rarity",
        y=selected_wr,
        color="Rarity",
        title="Win Rate Distribution by Rarity",
    )

    return (
        card_info,
        fig_sample,
        fig_pie,
        fig_bar,
        fig_iwd,
        fig_box,
        wr_descriptions[selected_wr],
    )


if __name__ == "__main__":
    app.run(debug=True)
