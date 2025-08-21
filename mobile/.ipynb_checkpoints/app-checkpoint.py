import streamlit as st
import pandas as pd
from core.query_executor import generate_failure_description_code, execute_query_code

st.set_page_config(page_title="📊 Smart QA Insights", layout="wide")
st.title("📱 Ask Anything About Device Test Results")

# Load CSV
df = pd.read_csv("mobile_test_data.csv")

# Clean and normalize
df["Device Type"] = df["Device Type"].astype(str).str.lower()
df["Status"] = df["Status"].astype(str).str.strip().str.lower()
df["Priority"] = df["Priority"].astype(str).str.strip().str.lower()
df["Tester"] = df["Tester"].astype(str).str.strip().str.lower()
df["Category"] = df["Category"].astype(str).str.strip()
df["Subcategory"] = df["Subcategory"].astype(str).str.strip()

# Schema + samples
columns = df.columns.tolist()
sample_rows = df.sample(n=min(3, len(df))).to_dict(orient="records")

# Input
question = st.text_input("🔍 Ask a question about failures, categories, devices, testers...")

if question:
    with st.spinner("🧠 GPT is generating Python code..."):
        code = generate_failure_description_code(question, columns, sample_rows)
        st.subheader("🧠 GPT Generated Code:")
        st.code(code, language="python")

        result = execute_query_code(code, df)

    # Output display
    if isinstance(result, list):
        if result:
            st.success("✅ Summary:")
            for item in result:
                st.markdown(f"- {item}")
        else:
            st.warning("⚠️ No matching results.")
    elif isinstance(result, pd.DataFrame):
        st.success("✅ Data:")
        st.dataframe(result)
    else:
        st.error("❌ Unexpected result format.")
