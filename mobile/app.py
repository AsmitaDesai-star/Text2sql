import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from core.query_executor import generate_failure_description_code, execute_query_code
from core.semantic_search import enhance_question_with_semantic_search

st.set_page_config(page_title="📊 Smart QA Insights", layout="wide")
st.title("📱 Mobile Test Data Analytics Dashboard")

# Load CSV
df = pd.read_csv("mobile_test_data.csv")

# Clean and normalize
df_original = df.copy()
df["Device Type"] = df["Device Type"].astype(str).str.lower()
df["Status"] = df["Status"].astype(str).str.strip().str.lower()
df["Priority"] = df["Priority"].astype(str).str.strip().str.lower()
df["Tester"] = df["Tester"].astype(str).str.strip().str.lower()
df["Category"] = df["Category"].astype(str).str.strip()
df["Subcategory"] = df["Subcategory"].astype(str).str.strip()

st.sidebar.title("Navigation")
page = st.sidebar.selectbox("Choose a page", ["Q&A Interface", "Interactive Dashboard"])

if page == "Q&A Interface":
    st.header("🔍 Ask Questions About Test Results")
    
    # Schema + samples
    columns = df.columns.tolist()
    sample_rows = df.sample(n=min(3, len(df))).to_dict(orient="records")

    # Input
    question = st.text_input("🔍 Ask a question about failures, categories, devices, testers...")
    
    st.markdown("**Example questions:**")
    st.markdown("- Which category failed testing and has high priority?")
    st.markdown("- Which test required the highest time?")
    st.markdown("- Which device type has the highest number of failures?")
    st.markdown("- Show me all failed tests with high importance")

    if question:
        with st.spinner("🧠 Processing your question..."):
            semantic_context = enhance_question_with_semantic_search(question)
            
            if semantic_context:
                st.info("🔍 Semantic matches found:")
                for context in semantic_context:
                    st.markdown(f"- {context}")
            
            code = generate_failure_description_code(question, columns, sample_rows)
            st.subheader("🧠 Generated Code:")
            st.code(code, language="python")

            result = execute_query_code(code, df)

        # Output display
        if isinstance(result, list):
            if result:
                st.success("✅ Results:")
                for item in result:
                    st.markdown(f"- {item}")
            else:
                st.warning("⚠️ No matching results.")
        elif isinstance(result, pd.DataFrame):
            st.success("✅ Data:")
            st.dataframe(result)
        elif isinstance(result, pd.Series):
            st.success("✅ Result:")
            st.write(result)
        else:
            st.success("✅ Result:")
            st.write(result)

elif page == "Interactive Dashboard":
    st.header("📊 Interactive Test Analytics Dashboard")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Tests", len(df_original))
    
    with col2:
        failed_tests = len(df_original[df_original["Status"].str.lower() == "fail"])
        st.metric("Failed Tests", failed_tests)
    
    with col3:
        avg_time = df_original["Execution Time (min)"].mean()
        st.metric("Avg Execution Time", f"{avg_time:.1f} min")
    
    with col4:
        high_priority = len(df_original[df_original["Priority"].str.lower() == "high"])
        st.metric("High Priority Tests", high_priority)
    
    st.subheader("🌅 Sunburst: Category → Subcategory → Device Type → Status")
    
    sunburst_data = df_original.groupby(["Category", "Subcategory", "Device Type", "Status"]).size().reset_index(name="count")
    
    fig_sunburst = px.sunburst(
        sunburst_data,
        path=["Category", "Subcategory", "Device Type", "Status"],
        values="count",
        title="Test Distribution Hierarchy",
        color="count",
        color_continuous_scale="Viridis"
    )
    fig_sunburst.update_layout(height=600)
    st.plotly_chart(fig_sunburst, use_container_width=True)
    
    st.subheader("🌊 Sankey: Category → Status → Priority")
    
    sankey_data = df_original.groupby(["Category", "Status", "Priority"]).size().reset_index(name="count")
    
    categories = list(df_original["Category"].unique())
    statuses = list(df_original["Status"].unique())
    priorities = list(df_original["Priority"].unique())
    
    all_nodes = categories + [f"Status: {s}" for s in statuses] + [f"Priority: {p}" for p in priorities]
    
    source = []
    target = []
    value = []
    
    for _, row in sankey_data.iterrows():
        cat_idx = categories.index(row["Category"])
        status_idx = len(categories) + statuses.index(row["Status"])
        priority_idx = len(categories) + len(statuses) + priorities.index(row["Priority"])
        
        source.extend([cat_idx, status_idx])
        target.extend([status_idx, priority_idx])
        value.extend([row["count"], row["count"]])
    
    fig_sankey = go.Figure(data=[go.Sankey(
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color="black", width=0.5),
            label=all_nodes,
            color="blue"
        ),
        link=dict(
            source=source,
            target=target,
            value=value
        )
    )])
    
    fig_sankey.update_layout(title_text="Test Flow: Category → Status → Priority", font_size=10, height=500)
    st.plotly_chart(fig_sankey, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Status Distribution")
        status_counts = df_original["Status"].value_counts()
        fig_pie_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Test Status Distribution",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig_pie_status, use_container_width=True)
    
    with col2:
        st.subheader("📊 Priority Distribution")
        priority_counts = df_original["Priority"].value_counts()
        fig_pie_priority = px.pie(
            values=priority_counts.values,
            names=priority_counts.index,
            title="Test Priority Distribution",
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie_priority, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Device Type Analysis")
        device_counts = df_original["Device Type"].value_counts().head(10)
        fig_bar_device = px.bar(
            x=device_counts.values,
            y=device_counts.index,
            orientation="h",
            title="Top 10 Device Types by Test Count",
            labels={"x": "Number of Tests", "y": "Device Type"}
        )
        fig_bar_device.update_layout(height=400)
        st.plotly_chart(fig_bar_device, use_container_width=True)
    
    with col2:
        st.subheader("📊 Category Analysis")
        category_counts = df_original["Category"].value_counts()
        fig_bar_category = px.bar(
            x=category_counts.index,
            y=category_counts.values,
            title="Test Count by Category",
            labels={"x": "Category", "y": "Number of Tests"}
        )
        fig_bar_category.update_xaxes(tickangle=45)
        fig_bar_category.update_layout(height=400)
        st.plotly_chart(fig_bar_category, use_container_width=True)
    
    st.subheader("⏱️ Execution Time Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_hist_time = px.histogram(
            df_original,
            x="Execution Time (min)",
            nbins=20,
            title="Distribution of Execution Times",
            labels={"x": "Execution Time (minutes)", "y": "Frequency"}
        )
        st.plotly_chart(fig_hist_time, use_container_width=True)
    
    with col2:
        time_by_category = df_original.groupby("Category")["Execution Time (min)"].mean().sort_values(ascending=False)
        fig_bar_time = px.bar(
            x=time_by_category.index,
            y=time_by_category.values,
            title="Average Execution Time by Category",
            labels={"x": "Category", "y": "Avg Execution Time (min)"}
        )
        fig_bar_time.update_xaxes(tickangle=45)
        st.plotly_chart(fig_bar_time, use_container_width=True)
