import streamlit as st
import pandas as pd

st.title("🛠️ Chart Editor")

uploaded = st.file_uploader("Upload Excel or CSV", type=["csv", "xlsx"])

if uploaded:
    if uploaded.name.endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)

    st.session_state.df = df
    st.dataframe(df.head())

    if 'charts' not in st.session_state:
        st.session_state.charts = []

    st.markdown("### ➕ Add New Chart")
    chart_type = st.selectbox("Chart Type", ["Bar", "Line", "Pie", "Donut", "KPI"])
    x = st.selectbox("X-Axis / Label", df.columns)
    y = None
    color = None
    group_by = None

    if chart_type not in ["KPI"]:
        y = st.selectbox("Y-Axis (Optional)", [None] + df.select_dtypes(include=['int', 'float']).columns.tolist())
        if chart_type in ["Bar", "Line"]:
            color = st.selectbox("Color Group (Optional)", [None] + df.columns.tolist())
            group_by = st.selectbox("Group By (Optional)", [None] + df.columns.tolist())

    apply_filter = st.checkbox("Add Top-N Filter")
    top_n = 10
    if apply_filter:
        top_n = st.slider("Select Top N", 1, 50, 10)

    theme = st.selectbox("Theme", ["light", "dark"])

    if st.button("Add Chart"):
        chart = {
            'type': chart_type,
            'x': x,
            'y': y,
            'color': color,
            'group_by': group_by,
            'top_n': top_n,
            'theme': theme
        }
        st.session_state.charts.append(chart)
        st.success("Chart Added Successfully!")

    st.markdown("---")
    st.markdown("### 🧾 Current Dashboard Setup")
    for idx, ch in enumerate(st.session_state.charts):
        st.json(ch)
        if st.button(f"❌ Delete Chart {idx+1}"):
            st.session_state.charts.pop(idx)
            st.experimental_rerun()
