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
