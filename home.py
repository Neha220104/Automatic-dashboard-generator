import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu
import plotly.io as pio
from fpdf import FPDF
import os

# ---------------------------
# Helper Functions
# ---------------------------

def generate_all_charts(df):
    charts = []
    for col in df.select_dtypes(include='number').columns:
        charts.append((f"Bar - {col}", px.bar(df, x=df.index, y=col, title=f"Bar Chart for {col}"), 'bar'))
        charts.append((f"Line - {col}", px.line(df, x=df.index, y=col, title=f"Line Chart for {col}"), 'line'))
        charts.append((f"Histogram - {col}", px.histogram(df, x=col, title=f"Histogram for {col}"), 'histogram'))
    for col in df.select_dtypes(include='object').columns:
        counts = df[col].value_counts().reset_index()
        counts.columns = [col, "Count"]
        charts.append((f"Pie - {col}", px.pie(counts, names=col, values="Count", title=f"Pie Chart for {col}"), 'pie'))
    for col1 in df.select_dtypes(include='number').columns:
        for col2 in df.select_dtypes(include='number').columns:
            if col1 != col2:
                charts.append((f"Scatter - {col1} vs {col2}", px.scatter(df, x=col1, y=col2, title=f"Scatter Plot for {col1} vs {col2}"), 'scatter'))
                charts.append((f"Bubble - {col1} vs {col2}", px.scatter(df, x=col1, y=col2, size=col1, title=f"Bubble Chart for {col1} vs {col2}"), 'bubble'))
    numeric_cols = df.select_dtypes(include='number').columns
    if len(numeric_cols) > 1:
        corr_matrix = df[numeric_cols].corr()
        charts.append(("Heatmap", px.imshow(corr_matrix, title="Correlation Heatmap"), 'heatmap'))
    return charts

def generate_kpi_cards(df):
    kpis = []
    for col in df.select_dtypes(include='number').columns[:4]:
        kpis.append((col, df[col].mean()))
    return kpis

def save_charts_to_images(charts):
    if not os.path.exists("charts"):
        os.makedirs("charts")
    paths = []
    for idx, (name, chart, _) in enumerate(charts):
        path = f"charts/chart_{idx}.png"
        chart.write_image(path)
        paths.append((name, path))
    return paths

def create_pdf_from_charts(chart_paths):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(200, 10, txt="AI Dashboard Report", ln=True, align="C")
    for name, path in chart_paths:
        pdf.add_page()
        pdf.set_font("Arial", "B", 12)
        pdf.cell(200, 10, txt=name, ln=True, align="L")
        pdf.image(path, w=180)
    pdf.output("dashboard_report.pdf")


def render_main_dashboard(df, charts):
    st.header("\U0001F4CA Main Dashboard")
    kpis = st.session_state.get("saved_kpis", [])
    if kpis:
        cols = st.columns(len(kpis))
        for i, (name, value) in enumerate(kpis):
            with cols[i]:
                st.markdown(f"""<div style='border-radius:15px; background-color:#f0f0f5; padding:15px; text-align:center;'><h4>{name}</h4><p style='font-size:24px; font-weight:bold;'>{round(value, 2)}</p></div>""", unsafe_allow_html=True)

    if charts:
        for i in range(0, len(charts), 2):
            cols = st.columns(2)
            for j in range(2):
                if i + j < len(charts):
                    with cols[j]:
                        st.plotly_chart(charts[i + j][1], use_container_width=True)

        if st.button("\U0001F4C5 Download Dashboard as PDF"):
            chart_paths = save_charts_to_images(charts)
            create_pdf_from_charts(chart_paths)
            with open("dashboard_report.pdf", "rb") as f:
                st.download_button("\U0001F4C4 Click to Download PDF", f, "dashboard_report.pdf", "application/pdf")
    else:
        st.info("No charts added from Recommender yet.")

# ---------------------------
# Streamlit App Start
# ---------------------------

st.set_page_config(page_title="AI Dashboard Generator", layout="wide")
st.title("\U0001F4C8 AI Dashboard Generator")

if "page" not in st.session_state:
    st.session_state.page = "Upload"

if st.session_state.page == "Upload":
    uploaded_file = st.file_uploader("Upload your Excel or CSV file", type=["xlsx", "csv"])
    if uploaded_file:
        if uploaded_file.name.endswith(".xlsx"):
            excel_file = pd.ExcelFile(uploaded_file)
            sheet_names = excel_file.sheet_names
            selected_sheet = st.selectbox("Select Sheet", sheet_names)
            df = excel_file.parse(selected_sheet)
        else:
            df = pd.read_csv(uploaded_file)

        st.session_state.df = df
        st.session_state.saved_kpis = generate_kpi_cards(df)
        st.session_state.recommended = generate_all_charts(df)[:6]
        st.session_state.page = "Main Dashboard"
        st.rerun()
    else:
        st.info("Please upload an Excel or CSV file to begin.")
else:
    df = st.session_state.df
    selected = option_menu("Navigation", ["Main Dashboard"], icons=["speedometer"], default_index=0)
    if selected == "Main Dashboard":
        render_main_dashboard(df, st.session_state.recommended)
