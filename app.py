
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(debug=True)

import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu
import plotly.io as pio
import streamlit.components.v1 as components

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

def render_main_dashboard(df, charts):
    st.header("📊 Main Dashboard")
    fullscreen = st.checkbox("🔳 Fullscreen Mode", key="fullscreen_toggle")
    if fullscreen:
        st.markdown("""<style>.main, .block-container { padding-top: 0rem !important; } header, footer { visibility: hidden; height: 0; }</style>""", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align:center;'>AI Dashboard</h1>", unsafe_allow_html=True)
    else:
        st.markdown("<h1 style='text-align:center;'>AI Dashboard Generator</h1>", unsafe_allow_html=True)

    kpis = st.session_state.get("saved_kpis", [])
    if kpis:
        cols = st.columns(len(kpis))
        for i, (name, value) in enumerate(kpis):
            with cols[i]:
                st.markdown(f"""<div style='border-radius:15px; background-color:#f0f0f5; padding:15px; text-align:center;'><h4>{name}</h4><p style='font-size:24px; font-weight:bold;'>{round(value, 2)}</p></div>""", unsafe_allow_html=True)

    if charts:
        cols_per_row = 3 if fullscreen else 2
        for i in range(0, len(charts), cols_per_row):
            cols = st.columns(cols_per_row)
            for j in range(cols_per_row):
                if i + j < len(charts):
                    with cols[j]:
                        st.markdown("<div style='border-radius:15px; background-color:#f9f9f9; padding:10px;'>", unsafe_allow_html=True)
                        # Add unique key here
                        st.plotly_chart(charts[i + j][1], use_container_width=True, key=f"chart_{i + j}")
                        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("No charts added from Recommender yet.")

    st.markdown("""
        <button onclick="captureDashboard()">📅 Download Dashboard as Image</button>
        <script src="https://html2canvas.hertzen.com/dist/html2canvas.min.js"></script>
        <script>
        function captureDashboard() {
            html2canvas(document.body).then(function(canvas) {
                let link = document.createElement('a');
                link.download = 'dashboard.png';
                link.href = canvas.toDataURL();
                link.click();
            });
        }
        </script>
    """, unsafe_allow_html=True)

def render_recommender(df):
    st.header("🧐 Chart Recommender")
    all_charts = generate_all_charts(df)
    kpis = generate_kpi_cards(df)
    st.subheader("📈 KPI Cards")
    for idx, (name, value) in enumerate(kpis):
        if st.button(f"Save {name} KPI to Dashboard", key=f"save_kpi_{idx}"):
            if "saved_kpis" not in st.session_state:
                st.session_state.saved_kpis = []
            st.session_state.saved_kpis.append((name, value))
            st.success(f"KPI - {name} saved to dashboard!")

    st.subheader("📉 Suggested Charts")
    chart_types = ["All", "bar", "line", "histogram", "pie", "scatter", "bubble", "heatmap"]
    selected_chart_type = st.selectbox("Filter by Chart Type", chart_types)
    filtered_charts = all_charts if selected_chart_type == "All" else [c for c in all_charts if c[2] == selected_chart_type]

    for idx, (name, chart, chart_type) in enumerate(filtered_charts):
        with st.expander(name):
            # Add unique key here
            st.plotly_chart(chart, use_container_width=True, key=f"recommender_chart_{idx}")
            if st.button(f"Save to Dashboard: {name}", key=f"save_{idx}"):
                st.session_state.recommended.append((name, chart, chart_type))
                st.success(f"{name} saved to dashboard!")

def render_editor(df):
    st.header("✏️ Chart Editor")
    numeric_cols = df.select_dtypes(include='number').columns.tolist()

    if "recommended" not in st.session_state or not st.session_state.recommended:
        st.warning("No charts to edit. Please save some charts from the Recommender first.")
    else:
        for idx, (name, chart, chart_type) in enumerate(st.session_state.recommended.copy()):
            st.subheader(f"Edit: {name}")
            col1, col2, col3 = st.columns(3)
            with col1:
                x_axis = st.selectbox("X-axis", df.columns, key=f"x_{idx}", index=0)
            with col2:
                y_axis = st.selectbox("Y-axis", numeric_cols, key=f"y_{idx}", index=0)
            with col3:
                new_type = st.selectbox("Chart Type", ["bar", "line", "histogram", "pie", "scatter", "bubble", "heatmap"], key=f"type_{idx}", index=["bar", "line", "histogram", "pie", "scatter", "bubble", "heatmap"].index(chart_type))

            try:
                if new_type == "bar":
                    fig = px.bar(df, x=x_axis, y=y_axis, title="Bar Chart")
                elif new_type == "line":
                    fig = px.line(df, x=x_axis, y=y_axis, title="Line Chart")
                elif new_type == "histogram":
                    fig = px.histogram(df, x=y_axis, title="Histogram")
                elif new_type == "pie":
                    pie_col = st.selectbox("Pie Column", df.select_dtypes(include='object').columns, key=f"piecol_{idx}")
                    counts = df[pie_col].value_counts().reset_index()
                    counts.columns = [pie_col, "Count"]
                    fig = px.pie(counts, names=pie_col, values="Count", title="Pie Chart")
                elif new_type == "scatter":
                    fig = px.scatter(df, x=x_axis, y=y_axis, title="Scatter Plot")
                elif new_type == "bubble":
                    fig = px.scatter(df, x=x_axis, y=y_axis, size=x_axis, title="Bubble Chart")
                elif new_type == "heatmap":
                    corr_matrix = df[numeric_cols].corr()
                    fig = px.imshow(corr_matrix, title="Correlation Heatmap")

                st.plotly_chart(fig, use_container_width=True, key=f"edit_chart_{idx}")

                if st.button(f"Update {name}", key=f"update_{idx}"):
                    st.session_state.recommended[idx] = (f"{new_type.title()} Chart - {y_axis}", fig, new_type)
                    st.success("Chart updated!")

                if st.button(f"Delete {name}", key=f"delete_{idx}"):
                    st.session_state.recommended.pop(idx)
                    st.rerun()

            except Exception as e:
                st.error(f"Error: {e}")

    # Add Chart Section
    st.subheader("➕ Add New Chart")
    new_type = st.selectbox("Select Chart Type", ["bar", "line", "histogram", "pie", "scatter", "bubble", "heatmap"], key="add_chart_type")
    x_axis = st.selectbox("X-axis", df.columns, key="add_x")
    y_axis = st.selectbox("Y-axis", numeric_cols, key="add_y")
    if st.button("Add Chart"):
        try:
            if new_type == "bar":
                fig = px.bar(df, x=x_axis, y=y_axis)
            elif new_type == "line":
                fig = px.line(df, x=x_axis, y=y_axis)
            elif new_type == "histogram":
                fig = px.histogram(df, x=y_axis)
            elif new_type == "pie":
                pie_col = st.selectbox("Pie Column", df.select_dtypes(include='object').columns, key="add_piecol")
                counts = df[pie_col].value_counts().reset_index()
                counts.columns = [pie_col, "Count"]
                fig = px.pie(counts, names=pie_col, values="Count")
            elif new_type == "scatter":
                fig = px.scatter(df, x=x_axis, y=y_axis)
            elif new_type == "bubble":
                fig = px.scatter(df, x=x_axis, y=y_axis, size=x_axis)
            elif new_type == "heatmap":
                corr_matrix = df[numeric_cols].corr()
                fig = px.imshow(corr_matrix)
            st.session_state.recommended.append((f"{new_type.title()} Chart - {y_axis}", fig, new_type))
            st.success("New chart added!")
        except Exception as e:
            st.error(f"Error: {e}")

def render_summary(df):
    st.header("📄 Dataset Summary")
    st.write("Shape:", df.shape)
    st.dataframe(df.describe())

def render_forecast(df):
    st.header("🔮 Forecast")
    numeric_cols = df.select_dtypes(include='number').columns.tolist()
    if numeric_cols:
        st.line_chart(df[numeric_cols])
    else:
        st.warning("No numeric columns to forecast.")

# ---------------------------
# Streamlit App Start
# ---------------------------

st.set_page_config(page_title="AI Dashboard Generator", layout="wide")
st.title("📈 AI Dashboard Generator")

color_options = {"White": "#FFFFFF", "Dark Blue": "#2C3E50", "Blue": "#3498DB", "Green": "#2ECC71", "Purple": "#9B59B6"}
selected_name = st.sidebar.selectbox("Select Theme", list(color_options.keys()))
selected_color = color_options[selected_name]

st.markdown(f"""
    <style>
        .main {{ background-color: {selected_color} !important; color: {"#000000" if selected_color != "#2C3E50" else "#ECF0F1"} !important; }}
        .stApp {{ background-color: {selected_color} !important; }}
    </style>
""", unsafe_allow_html=True)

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
        st.session_state.page = "Recommender"
        st.rerun()
    else:
        st.info("Please upload an Excel or CSV file to begin.")
else:
    df = st.session_state.df
    with st.sidebar:
        selected = option_menu(
            "Navigation",
            ["Main Dashboard", "Recommender", "Editor", "Summary", "Forecast"],
            icons=["speedometer", "lightbulb", "pencil", "file-text", "chart-line"],
            default_index=0,
        )

    if selected == "Main Dashboard":
        render_main_dashboard(df, st.session_state.recommended)
    elif selected == "Recommender":
        render_recommender(df)
    elif selected == "Editor":
        render_editor(df)
    elif selected == "Summary":
        render_summary(df)
    elif selected == "Forecast":
        render_forecast(df)
