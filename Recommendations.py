import streamlit as st
import pandas as pd
import seaborn as sns

st.title("🤖 Chart Recommendations")

if 'df' not in st.session_state:
    st.warning("Upload and load a file in Editor page first.")
else:
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=['int', 'float']).columns.tolist()
    obj_cols = df.select_dtypes(include='object').columns.tolist()

    st.subheader("📌 Suggested Charts")
    if len(numeric_cols) >= 2:
        st.write("Scatter Plot (2 numerical columns)")
        st.pyplot(sns.pairplot(df[numeric_cols[:3]]))

    if len(obj_cols) >= 1 and len(numeric_cols) >= 1:
        for cat in obj_cols[:1]:
            st.write(f"Bar Chart by {cat}")
            st.bar_chart(df.groupby(cat)[numeric_cols[0]].sum())
