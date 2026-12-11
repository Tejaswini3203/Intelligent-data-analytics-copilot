import os


import pandas as pd
import plotly.express as px
import streamlit as st
import requests

# FastAPI backend URL
API_BASE_URL = "https://intelligent-data-analytics-copilot.onrender.com"


# ============================================================
# FASTAPI BACKEND CONNECTION FUNCTIONS
# ============================================================

def check_backend_connection():
    """Check whether FastAPI backend is running."""

    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5
        )

        if response.status_code == 200:
            return True

        return False

    except requests.exceptions.RequestException:
        return False


def get_dashboard_data():
    """Retrieve dashboard statistics from FastAPI."""

    try:
        response = requests.get(
            f"{API_BASE_URL}/dashboard",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "error": str(error)
        }


def get_analysis_history_data():
    """Retrieve analysis history from FastAPI."""

    try:
        response = requests.get(
            f"{API_BASE_URL}/analysis-history",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "error": str(error)
        }


def get_datasets_data():
    """Retrieve saved datasets from FastAPI."""

    try:
        response = requests.get(
            f"{API_BASE_URL}/datasets",
            timeout=10
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.RequestException as error:
        return {
            "error": str(error)
        }



def register_dataset_with_backend(df, filename):
    """Register an uploaded dataset in the backend database."""

    try:
        file_type = os.path.splitext(filename)[1].replace(".", "").lower()
        response = requests.post(
            f"{API_BASE_URL}/frontend/datasets",
            json={
                "filename": filename,
                "total_rows": int(len(df)),
                "total_columns": int(len(df.columns)),
                "file_type": file_type
            },
            timeout=30
        )
        response.raise_for_status()
        return response.json().get("dataset_id")

    except (requests.exceptions.RequestException, ValueError) as error:
        st.warning(f"Could not save dataset to backend: {error}")
        return None


def record_backend_activity(dataset_id, analysis_type, description):
    """Save a completed frontend analysis in the backend database."""

    if not dataset_id:
        return False

    try:
        response = requests.post(
            f"{API_BASE_URL}/frontend/analysis",
            json={
                "dataset_id": int(dataset_id),
                "analysis_type": analysis_type,
                "description": description
            },
            timeout=30
        )
        response.raise_for_status()
        return True

    except (requests.exceptions.RequestException, ValueError) as error:
        st.warning(f"Could not save {analysis_type} activity: {error}")
        return False

from modules.data_upload import (
    load_dataset,
    dataset_profile,
    missing_values_report,
)

from modules.preprocessing import clean_dataset

from modules.eda import (
    get_numeric_columns,
    get_categorical_columns,
    create_histogram,
    create_category_chart,
    create_scatter_plot,
    create_correlation_heatmap,
)

from modules.ai_assistant import ask_ai_about_dataset

from modules.query_engine import (
    generate_sql_query,
    execute_sql_query,
)

from modules.ml_analytics import (
    perform_clustering,
    detect_anomalies,
)

from modules.report_generator import generate_pdf_report


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Intelligent Data Analytics Copilot",
    page_icon="📈",
    layout="wide",
)


# ==================================================
# 2. LOAD CUSTOM CSS
# ==================================================

def load_css():
    try:
        with open("assets/style.css", "r", encoding="utf-8") as css_file:
            st.markdown(
                f"<style>{css_file.read()}</style>",
                unsafe_allow_html=True,
            )
    except FileNotFoundError:
        st.warning("CSS file not found: assets/style.css")


load_css()


# ==================================================
# 3. SESSION STATE INITIALIZATION
# ==================================================

default_values = {
    "dataset": None,
    "cleaned_dataset": None,
    "cleaning_summary": None,
    "chat_messages": [],
    "uploaded_file_name": None,
    "backend_dataset_id": None,
    "sql_question": "",
    "sql_generated": None,
    "sql_result": None,
    "sql_generation_error": None,
    "sql_execution_error": None,
    "cluster_result": None,
    "anomaly_result": None,
}

for key, value in default_values.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# 4. APPLICATION HEADER
# ==================================================

st.title("📊 Intelligent Data Analytics Copilot")

st.markdown(
    "### Your intelligent workspace for data analytics, "
    "visualization and AI-powered insights."
)

st.divider()


# ==================================================
# 5. SIDEBAR
# ==================================================

st.sidebar.title("🚀 Analytics Copilot")

st.sidebar.markdown(
    """
    ### Available Features

    - 📁 Dataset Upload
    - 📌 Dataset Overview
    - 🔍 Data Profiling
    - 🧹 Data Cleaning
    - 📊 Exploratory Analysis
    - 🤖 AI Data Assistant
    - 💬 Natural Language SQL
    - 🧠 Machine Learning Analytics
    - 📄 Automated PDF Reports
    """
)

st.sidebar.divider()

st.sidebar.caption(
    "Intelligent Data Analytics Copilot | Final Year Project"
)


# ==================================================
# 6. DATASET UPLOAD
# ==================================================

st.header("📁 Upload Your Dataset")

uploaded_file = st.file_uploader(
    "Upload a CSV or Excel file",
    type=["csv", "xlsx", "xls"],
)


if uploaded_file is not None:

    df = load_dataset(uploaded_file)

    if df is not None:

        # Reset stored results when the uploaded filename changes.
        if st.session_state["uploaded_file_name"] != uploaded_file.name:

            st.session_state["cleaned_dataset"] = None
            st.session_state["cleaning_summary"] = None
            st.session_state["chat_messages"] = []

            st.session_state["sql_question"] = ""
            st.session_state["sql_generated"] = None
            st.session_state["sql_result"] = None
            st.session_state["sql_generation_error"] = None
            st.session_state["sql_execution_error"] = None

            st.session_state["cluster_result"] = None
            st.session_state["anomaly_result"] = None

            st.session_state["uploaded_file_name"] = uploaded_file.name
            st.session_state["backend_dataset_id"] = None

        st.session_state["dataset"] = df

        # Register this upload once, then reuse its ID for analysis records.
        if st.session_state["backend_dataset_id"] is None:
            saved_dataset_id = register_dataset_with_backend(df, uploaded_file.name)
            if saved_dataset_id is not None:
                st.session_state["backend_dataset_id"] = saved_dataset_id
                record_backend_activity(
                    saved_dataset_id,
                    "Exploratory Data Analysis",
                    "Dataset profiling and exploratory visualizations were generated."
                )

        st.success("Dataset uploaded successfully!")

        # ==================================================
        # 7. DATASET OVERVIEW
        # ==================================================

        st.header("📌 Dataset Overview")

        profile = dataset_profile(df)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Rows", f"{profile['Rows']:,}")
        col2.metric("Total Columns", f"{profile['Columns']:,}")
        col3.metric("Missing Values", f"{profile['Missing Values']:,}")
        col4.metric("Duplicate Rows", f"{profile['Duplicate Rows']:,}")

        st.divider()

        # ==================================================
        # 8. DATASET PREVIEW
        # ==================================================

        st.header("👀 Dataset Preview")

        st.dataframe(
            df.head(100),
            use_container_width=True,
        )

        st.divider()

        # ==================================================
        # 9. COLUMN INFORMATION
        # ==================================================

        st.header("🔍 Column Information")

        column_info = pd.DataFrame(
            {
                "Column Name": df.columns,
                "Data Type": df.dtypes.astype(str).values,
                "Non-Null Values": df.notnull().sum().values,
                "Unique Values": df.nunique().values,
            }
        )

        st.dataframe(
            column_info,
            use_container_width=True,
        )

        st.divider()

        # ==================================================
        # 10. MISSING VALUE ANALYSIS
        # ==================================================

        st.header("⚠️ Missing Value Analysis")

        missing_report = missing_values_report(df)

        st.dataframe(
            missing_report,
            use_container_width=True,
        )

        missing_chart_data = missing_report[
            missing_report["Missing Values"] > 0
        ]

        if not missing_chart_data.empty:

            fig_missing = px.bar(
                missing_chart_data,
                x="Column",
                y="Missing Values",
                title="Missing Values by Column",
                color_discrete_sequence=["#7185D8"],
            )

            st.plotly_chart(
                fig_missing,
                use_container_width=True,
            )

        else:
            st.success("No missing values found!")

        st.divider()

        # ==================================================
        # 11. STATISTICAL SUMMARY
        # ==================================================

        st.header("📈 Statistical Summary")

        st.dataframe(
            df.describe(include="all").transpose(),
            use_container_width=True,
        )

        st.divider()

        # ==================================================
        # 12. EXPLORATORY DATA ANALYSIS
        # ==================================================

        st.header("📊 Exploratory Data Analysis")

        numeric_columns = get_numeric_columns(df)
        categorical_columns = get_categorical_columns(df)

        # 12.1 Numerical distribution

        st.subheader("1. Numerical Data Distribution")

        if numeric_columns:

            selected_column = st.selectbox(
                "Choose a numerical column",
                numeric_columns,
                key="eda_histogram_column",
            )

            histogram = create_histogram(
                df,
                selected_column,
            )

            st.plotly_chart(
                histogram,
                use_container_width=True,
            )

        else:
            st.info("No numerical columns available.")

        st.divider()

        # 12.2 Categorical analysis

        st.subheader("2. Categorical Data Analysis")

        if categorical_columns:

            selected_category = st.selectbox(
                "Choose a categorical column",
                categorical_columns,
                key="eda_category_column",
            )

            category_chart = create_category_chart(
                df,
                selected_category,
            )

            st.plotly_chart(
                category_chart,
                use_container_width=True,
            )

        else:
            st.info("No categorical columns available.")

        st.divider()

        # 12.3 Relationship analysis

        st.subheader("3. Relationship Between Numerical Variables")

        if len(numeric_columns) >= 2:

            col1, col2 = st.columns(2)

            with col1:
                x_column = st.selectbox(
                    "Select X-axis",
                    numeric_columns,
                    index=0,
                    key="eda_x_column",
                )

            with col2:
                y_column = st.selectbox(
                    "Select Y-axis",
                    numeric_columns,
                    index=1,
                    key="eda_y_column",
                )

            scatter_chart = create_scatter_plot(
                df,
                x_column,
                y_column,
            )

            st.plotly_chart(
                scatter_chart,
                use_container_width=True,
            )

        else:
            st.info(
                "At least two numerical columns are needed "
                "for a scatter plot."
            )

        st.divider()

        # 12.4 Correlation heatmap

        st.subheader("4. Correlation Heatmap")

        correlation_chart = create_correlation_heatmap(df)

        if correlation_chart is not None:

            st.plotly_chart(
                correlation_chart,
                use_container_width=True,
            )

        else:
            st.info(
                "At least two numerical columns are needed "
                "for correlation analysis."
            )

        st.divider()

        # ==================================================
        # 13. DATA CLEANING
        # ==================================================

        st.header("🧹 Data Cleaning and Preprocessing")

        st.write(
            "Choose how you want to handle duplicate records "
            "and missing values."
        )

        remove_duplicates = st.checkbox(
            "Remove duplicate rows",
            value=True,
            key="remove_duplicates",
        )

        numeric_strategy = st.selectbox(
            "Numerical missing value strategy",
            ["median", "mean"],
            key="numeric_strategy",
        )

        categorical_strategy = st.selectbox(
            "Categorical missing value strategy",
            ["mode", "unknown"],
            format_func=lambda x: (
                "Most frequent value (Mode)"
                if x == "mode"
                else "Replace with Unknown"
            ),
            key="categorical_strategy",
        )

        if st.button(
            "🧹 Clean Dataset",
            type="primary",
            use_container_width=True,
        ):

            try:

                cleaned_df, cleaning_summary = clean_dataset(
                    df,
                    remove_duplicates=remove_duplicates,
                    numeric_strategy=numeric_strategy,
                    categorical_strategy=categorical_strategy,
                )

                st.session_state["cleaned_dataset"] = cleaned_df
                st.session_state["cleaning_summary"] = cleaning_summary

                record_backend_activity(
                    st.session_state.get("backend_dataset_id"),
                    "Data Cleaning",
                    f"Data cleaning completed. Rows before: {len(df)}; rows after: {len(cleaned_df)}."
                )

                st.success("Dataset cleaned successfully!")

            except Exception as error:
                st.error(f"Cleaning error: {error}")

        # Display cleaning results

        if st.session_state["cleaned_dataset"] is not None:

            cleaned_df = st.session_state["cleaned_dataset"]
            cleaning_summary = st.session_state["cleaning_summary"]

            st.subheader("📊 Cleaning Results")

            result1, result2, result3, result4 = st.columns(4)

            result1.metric(
                "Original Rows",
                cleaning_summary["Original Rows"],
            )

            result2.metric(
                "Rows After Cleaning",
                cleaning_summary["Rows After Cleaning"],
            )

            result3.metric(
                "Missing Values Before",
                cleaning_summary["Missing Values Before"],
            )

            result4.metric(
                "Missing Values After",
                cleaning_summary["Missing Values After"],
            )

            st.write(
                f"**Duplicate rows found:** "
                f"{cleaning_summary['Duplicates Found']}"
            )

            st.write(
                f"**Rows removed:** "
                f"{cleaning_summary['Rows Removed']}"
            )

            st.subheader("Before and After Comparison")

            comparison_col1, comparison_col2 = st.columns(2)

            with comparison_col1:

                st.markdown("**Original Dataset**")

                st.dataframe(
                    df.head(100),
                    use_container_width=True,
                )

            with comparison_col2:

                st.markdown("**Cleaned Dataset**")

                st.dataframe(
                    cleaned_df.head(100),
                    use_container_width=True,
                )

            st.subheader("📥 Download Cleaned Dataset")

            csv_data = cleaned_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                label="Download Cleaned CSV",
                data=csv_data,
                file_name="cleaned_dataset.csv",
                mime="text/csv",
                use_container_width=True,
            )

        st.divider()

        # ==================================================
        # 14. AI DATA ASSISTANT
        # ==================================================

        st.header("🤖 AI Data Assistant")

        st.write(
            "Ask questions about your dataset and receive "
            "AI-generated explanations based on calculated statistics."
        )

        st.info(
            "Example: What is the average spending? "
            "Which customer city appears most frequently?"
        )

        # Display previous conversation

        for message in st.session_state["chat_messages"]:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Chat input

        user_question = st.chat_input(
            "Ask something about your dataset..."
        )

        if user_question:

            st.session_state["chat_messages"].append(
                {
                    "role": "user",
                    "content": user_question,
                }
            )

            with st.chat_message("user"):
                st.markdown(user_question)

            with st.chat_message("assistant"):

                with st.spinner("Analyzing your dataset..."):

                    answer = ask_ai_about_dataset(
                        df,
                        user_question,
                    )

                st.markdown(answer)

            if answer and "Unable to generate an AI response" not in str(answer):
                record_backend_activity(
                    st.session_state.get("backend_dataset_id"),
                    "AI Assistant",
                    f"AI answered the question: {user_question}"
                )

            st.session_state["chat_messages"].append(
                {
                    "role": "assistant",
                    "content": answer,
                }
            )

        if st.button("Clear AI Conversation"):

            st.session_state["chat_messages"] = []
            st.rerun()

        st.divider()

        # ==================================================
        # 15. NATURAL LANGUAGE SQL QUERY ENGINE
        # ==================================================

        st.header("💬 AI-Powered SQL Query Engine")

        st.write(
            "Ask questions about your uploaded dataset in normal English. "
            "Gemini AI will generate SQL, and DuckDB will execute it."
        )

        st.info(
            "Try questions such as:\n"
            "- What is the average spending?\n"
            "- Show all customers from Hyderabad.\n"
            "- Which customer has the highest spending?\n"
            "- Count the total number of records."
        )

        st.caption(
            "Queries run against the original uploaded dataset "
            "using the table name uploaded_data."
        )

        with st.form("sql_query_form"):

            sql_question = st.text_area(
                "Enter your question in natural language",
                placeholder="Example: What is the average spending?",
                height=100,
                key="sql_question",
            )

            generate_button = st.form_submit_button(
                "🚀 Generate SQL and Execute",
                use_container_width=True,
            )

        if generate_button:

            st.session_state["sql_generated"] = None
            st.session_state["sql_result"] = None
            st.session_state["sql_generation_error"] = None
            st.session_state["sql_execution_error"] = None

            if not sql_question.strip():

                st.warning("Please enter a question first.")

            else:

                with st.spinner("Gemini is generating your SQL query..."):

                    generated_sql, generation_error = generate_sql_query(
                        df,
                        sql_question,
                    )

                if generation_error:

                    st.session_state["sql_generation_error"] = generation_error

                else:

                    st.session_state["sql_generated"] = generated_sql

                    with st.spinner("DuckDB is executing your SQL query..."):

                        query_result, execution_error = execute_sql_query(
                            df,
                            generated_sql,
                        )

                    st.session_state["sql_result"] = query_result
                    st.session_state["sql_execution_error"] = execution_error

                    if execution_error is None and query_result is not None:
                        record_backend_activity(
                            st.session_state.get("backend_dataset_id"),
                            "Natural Language SQL",
                            f"Question: {sql_question} | SQL: {generated_sql}"
                        )

        # Display SQL generation errors

        if st.session_state["sql_generation_error"]:

            st.error(
                f"SQL generation failed: "
                f"{st.session_state['sql_generation_error']}"
            )

        # Display generated SQL

        if st.session_state["sql_generated"]:

            st.subheader("📝 Generated SQL Query")

            st.code(
                st.session_state["sql_generated"],
                language="sql",
            )

        # Display execution errors

        if st.session_state["sql_execution_error"]:

            st.error(
                f"SQL execution failed: "
                f"{st.session_state['sql_execution_error']}"
            )

        # Display query results

        if st.session_state["sql_result"] is not None:

            st.subheader("📊 SQL Query Results")

            query_result = st.session_state["sql_result"]

            if not query_result.empty:

                st.success("SQL query executed successfully!")

                st.dataframe(
                    query_result,
                    use_container_width=True,
                )

                st.caption(
                    f"Returned {len(query_result)} row(s) "
                    f"and {len(query_result.columns)} column(s)."
                )

                result_csv = query_result.to_csv(
                    index=False
                ).encode("utf-8-sig")

                st.download_button(
                    label="📥 Download Query Results",
                    data=result_csv,
                    file_name="sql_query_results.csv",
                    mime="text/csv",
                    key="download_sql_results",
                )

            else:

                st.success(
                    "SQL query executed successfully, "
                    "but no records matched the query."
                )

        st.divider()

        # ==================================================
        # 16. MACHINE LEARNING ANALYTICS
        # ==================================================

        st.header("🧠 Machine Learning Analytics")

        st.write(
            "Discover patterns, group similar records and identify "
            "unusual observations using machine learning algorithms."
        )

        ml_tab1, ml_tab2 = st.tabs(
            [
                "🔵 K-Means Clustering",
                "🔴 Anomaly Detection",
            ]
        )

        # --------------------------------------------------
        # 16.1 K-MEANS CLUSTERING
        # --------------------------------------------------

        with ml_tab1:

            st.subheader("K-Means Clustering")

            st.write(
                "K-Means groups records based on similarities "
                "in their numerical features."
            )

            if len(numeric_columns) == 0:

                st.warning(
                    "Clustering requires at least one numerical column."
                )

            elif len(df) < 2:

                st.warning(
                    "At least two records are required for clustering."
                )

            else:

                max_clusters = min(10, len(df))
                default_clusters = min(3, max_clusters)

                selected_clusters = st.slider(
                    "Select number of clusters",
                    min_value=2,
                    max_value=max_clusters,
                    value=default_clusters,
                    key="ml_cluster_count",
                )

                if st.button(
                    "🚀 Run K-Means Clustering",
                    use_container_width=True,
                    key="run_clustering",
                ):

                    with st.spinner("Performing K-Means clustering..."):

                        cluster_result, cluster_error = perform_clustering(
                            df,
                            n_clusters=selected_clusters,
                        )

                    if cluster_error:

                        st.error(cluster_error)

                    else:

                        st.session_state["cluster_result"] = cluster_result
                        record_backend_activity(
                            st.session_state.get("backend_dataset_id"),
                            "K-Means Clustering",
                            f"K-Means clustering completed successfully with {selected_clusters} clusters."
                        )

                        st.success(
                            "K-Means clustering completed successfully!"
                        )

                cluster_result = st.session_state["cluster_result"]

                if cluster_result is not None:

                    clustered_df = cluster_result["results"]
                    cluster_summary = cluster_result["summary"]

                    st.subheader("📊 Cluster Summary")

                    st.dataframe(
                        cluster_summary,
                        use_container_width=True,
                    )

                    cluster_chart = px.bar(
                        cluster_summary,
                        x="Cluster",
                        y="Number of Records",
                        title="Records in Each Cluster",
                        color="Cluster",
                        color_continuous_scale="Blues",
                    )

                    st.plotly_chart(
                        cluster_chart,
                        use_container_width=True,
                    )

                    st.subheader("Cluster Visualization")

                    if len(numeric_columns) >= 2:

                        chart_col1, chart_col2 = st.columns(2)

                        with chart_col1:

                            cluster_x = st.selectbox(
                                "Choose X-axis column",
                                numeric_columns,
                                key="cluster_x_column",
                            )

                        with chart_col2:

                            cluster_y = st.selectbox(
                                "Choose Y-axis column",
                                numeric_columns,
                                index=1,
                                key="cluster_y_column",
                            )

                        chart_data = clustered_df.copy()
                        chart_data["Cluster Label"] = (
                            chart_data["Cluster"].astype(str)
                        )

                        cluster_scatter = px.scatter(
                            chart_data,
                            x=cluster_x,
                            y=cluster_y,
                            color="Cluster Label",
                            title="K-Means Cluster Visualization",
                            hover_data=["Cluster"],
                            color_discrete_sequence=px.colors.qualitative.Set2,
                        )

                        st.plotly_chart(
                            cluster_scatter,
                            use_container_width=True,
                        )

                    else:

                        st.info(
                            "At least two numerical columns are needed "
                            "for a two-dimensional cluster chart."
                        )

                    st.subheader("Clustered Dataset")

                    st.dataframe(
                        clustered_df,
                        use_container_width=True,
                    )

                    cluster_csv = clustered_df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        label="📥 Download Clustered Dataset",
                        data=cluster_csv,
                        file_name="clustered_dataset.csv",
                        mime="text/csv",
                        key="download_clustered_dataset",
                    )

                    st.caption(
                        "Cluster labels are algorithm-generated groups. "
                        "They do not represent verified categories."
                    )

        # --------------------------------------------------
        # 16.2 ANOMALY DETECTION
        # --------------------------------------------------

        with ml_tab2:

            st.subheader("Isolation Forest Anomaly Detection")

            st.write(
                "Isolation Forest identifies records that differ "
                "from the general numerical patterns in your dataset."
            )

            if len(numeric_columns) == 0:

                st.warning(
                    "Anomaly detection requires numerical columns."
                )

            elif len(df) < 3:

                st.warning(
                    "At least three records are required for "
                    "anomaly detection."
                )

            else:

                contamination = st.slider(
                    "Expected proportion of anomalies",
                    min_value=0.01,
                    max_value=0.40,
                    value=0.10,
                    step=0.01,
                    key="anomaly_contamination",
                )

                st.caption(
                    "This setting controls the expected proportion "
                    "of unusual records identified by the algorithm."
                )

                if st.button(
                    "🔍 Detect Anomalies",
                    use_container_width=True,
                    key="run_anomaly_detection",
                ):

                    with st.spinner("Detecting unusual records..."):

                        anomaly_result, anomaly_error = detect_anomalies(
                            df,
                            contamination=contamination,
                        )

                    if anomaly_error:

                        st.error(anomaly_error)

                    else:

                        st.session_state["anomaly_result"] = anomaly_result
                        record_backend_activity(
                            st.session_state.get("backend_dataset_id"),
                            "Anomaly Detection",
                            f"Isolation Forest anomaly detection completed. Contamination: {contamination}."
                        )

                        st.success(
                            "Anomaly detection completed successfully!"
                        )

                anomaly_result = st.session_state["anomaly_result"]

                if anomaly_result is not None:

                    anomaly_df = anomaly_result["results"]
                    anomaly_summary = anomaly_result["summary"]

                    st.subheader("📊 Anomaly Detection Summary")

                    metric1, metric2, metric3 = st.columns(3)

                    metric1.metric(
                        "Total Records",
                        anomaly_summary["Total Records"],
                    )

                    metric2.metric(
                        "Normal Records",
                        anomaly_summary["Normal Records"],
                    )

                    metric3.metric(
                        "Anomalies Detected",
                        anomaly_summary["Anomalies Detected"],
                    )

                    anomaly_chart_data = pd.DataFrame(
                        {
                            "Record Type": ["Normal", "Anomaly"],
                            "Number of Records": [
                                anomaly_summary["Normal Records"],
                                anomaly_summary["Anomalies Detected"],
                            ],
                        }
                    )

                    anomaly_chart = px.pie(
                        anomaly_chart_data,
                        names="Record Type",
                        values="Number of Records",
                        title="Normal Records vs Anomalies",
                        color_discrete_sequence=["#7185D8", "#E58B91"],
                        hole=0.4,
                    )

                    st.plotly_chart(
                        anomaly_chart,
                        use_container_width=True,
                    )

                    st.subheader("Detected Anomaly Records")

                    anomalies_only = anomaly_df[
                        anomaly_df["Anomaly Status"] == "Anomaly"
                    ]

                    if not anomalies_only.empty:

                        st.dataframe(
                            anomalies_only,
                            use_container_width=True,
                        )

                    else:

                        st.info(
                            "No anomalies were identified in this run."
                        )

                    st.subheader("Complete Anomaly Results")

                    st.dataframe(
                        anomaly_df,
                        use_container_width=True,
                    )

                    anomaly_csv = anomaly_df.to_csv(
                        index=False
                    ).encode("utf-8-sig")

                    st.download_button(
                        label="📥 Download Anomaly Results",
                        data=anomaly_csv,
                        file_name="anomaly_detection_results.csv",
                        mime="text/csv",
                        key="download_anomaly_results",
                    )

                    st.caption(
                        "An anomaly is an unusual observation according "
                        "to the model, not necessarily an incorrect record."
                    )

        st.divider()

        # ==================================================
        # 17. AUTOMATED PDF REPORT GENERATOR
        # ==================================================

        st.header("📄 Automated PDF Report Generator")

        st.write(
            "Generate a professional PDF report containing "
            "dataset statistics, column information, missing "
            "values and data cleaning results."
        )

        st.info(
            "The report includes dataset overview, statistical summary, "
            "missing-value analysis, column information and a dataset preview."
        )

        if st.button(
            "📄 Generate PDF Report",
            use_container_width=True,
            type="primary",
            key="generate_pdf_report",
        ):

            try:

                os.makedirs("reports", exist_ok=True)

                report_path = os.path.join(
                    "reports",
                    "analytics_report.pdf",
                )

                cleaning_summary = st.session_state.get(
                    "cleaning_summary"
                )

                with st.spinner("Generating your PDF report..."):

                    generate_pdf_report(
                        df,
                        report_path,
                        cleaning_summary=cleaning_summary,
                    )

                with open(report_path, "rb") as pdf_file:
                    pdf_data = pdf_file.read()

                st.session_state["generated_pdf_data"] = pdf_data

                st.success("PDF report generated successfully!")

            except Exception as error:

                st.error(
                    f"Unable to generate PDF report: {error}"
                )

        if st.session_state.get("generated_pdf_data") is not None:

            st.download_button(
                label="⬇️ Download Analytics Report",
                data=st.session_state["generated_pdf_data"],
                file_name="analytics_report.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_analytics_report",
            )

        st.divider()

        # ==================================================
        # 18. PROJECT STATUS
        # ==================================================

        st.subheader("🚀 Analytics Copilot Features")

        feature_col1, feature_col2, feature_col3 = st.columns(3)

        with feature_col1:
            st.success("Dataset Analysis")
            st.caption("Upload, profiling and visualization")

        with feature_col2:
            st.success("AI and SQL Analytics")
            st.caption("Gemini AI and DuckDB query engine")

        with feature_col3:
            st.success("Machine Learning")
            st.caption("Clustering and anomaly detection")


    else:

        st.error(
            "Unable to load the uploaded dataset. "
            "Please check the file and try again."
        )


else:

    # ==================================================
    # 19. EMPTY DASHBOARD
    # ==================================================

    st.info(
        "Upload a CSV or Excel file to begin your analysis."
    )

    st.markdown(
        """
        ### Welcome to your Analytics Workspace!

        **Available Features**

        - Dataset uploading
        - Automatic dataset profiling
        - Missing value analysis
        - Statistical summaries
        - Exploratory data analysis
        - Interactive visualizations
        - Data cleaning and preprocessing
        - Cleaned CSV downloads
        - Gemini AI Data Assistant
        - Natural language SQL queries
        - K-Means clustering
        - Isolation Forest anomaly detection
        - Automated PDF reports
        """
    )


# ============================================================
# BACKEND STATUS AND ANALYTICS DASHBOARD
# ============================================================

st.sidebar.markdown("---")
st.sidebar.subheader("Backend Connection")

if check_backend_connection():
    st.sidebar.success("Backend Connected")
else:
    st.sidebar.error("Backend Disconnected")


# ============================================================
# BACKEND DASHBOARD
# ============================================================

st.markdown("---")
st.header("Backend Analytics Dashboard")

if st.button("Refresh Backend Dashboard"):

    if check_backend_connection():

        dashboard_data = get_dashboard_data()

        if "error" not in dashboard_data:

            stats = dashboard_data.get(
                "dashboard", {}
            )

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Total Datasets",
                    stats.get("total_datasets", 0)
                )

            with col2:
                st.metric(
                    "Total Analyses",
                    stats.get("total_analyses", 0)
                )

            st.subheader("Analysis Breakdown")

            analysis_types = {
                "Data Cleaning": stats.get("data_cleaning_count", 0),
                "EDA": stats.get("eda_count", 0),
                "AI Assistant": stats.get("ai_assistant_count", 0),
                "SQL Queries": stats.get("sql_query_count", 0),
                "Clustering": stats.get("clustering_count", 0),
                "Anomaly Detection": stats.get("anomaly_detection_count", 0)
            }

            breakdown_df = pd.DataFrame(
                list(analysis_types.items()),
                columns=["Analysis Type", "Count"]
            )

            st.bar_chart(
                breakdown_df.set_index("Analysis Type")
            )

        else:
            st.error(dashboard_data["error"])

    else:
        st.error(
            "Cannot connect to FastAPI backend. "
            "Please start the backend server."
        )


# ============================================================
# RECENT ANALYSIS HISTORY
# ============================================================

st.subheader("Recent Analysis History")

if st.button("Load Analysis History"):

    history_data = get_analysis_history_data()

    if "error" not in history_data:

        history = history_data.get("history", [])

        if history:

            history_df = pd.DataFrame(history)

            st.dataframe(
                history_df,
                use_container_width=True
            )

        else:
            st.info("No analysis history found.")

    else:
        st.error(history_data["error"])


# ============================================================
# SAVED DATASETS
# ============================================================

st.markdown("---")
st.header("Saved Datasets")

if st.button("Load Saved Datasets"):

    datasets_data = get_datasets_data()

    if "error" not in datasets_data:

        datasets = datasets_data.get("datasets", [])

        if datasets:

            datasets_df = pd.DataFrame(datasets)

            st.metric(
                "Total Saved Datasets",
                len(datasets)
            )

            st.dataframe(
                datasets_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No saved datasets found.")

    else:
        st.error(datasets_data["error"])

# ============================================================
# INTERACTIVE ANALYTICS VISUALIZATION
# ============================================================

st.markdown("---")
st.header("Interactive Analytics Visualization")

if st.button("Generate Analytics Visualizations"):

    dashboard_data = get_dashboard_data()

    if "error" not in dashboard_data:

        stats = dashboard_data.get("dashboard", {})

        chart_df = pd.DataFrame({
            "Analysis Type": [
                "Data Cleaning",
                "EDA",
                "AI Assistant",
                "SQL Queries",
                "Clustering",
                "Anomaly Detection"
            ],
            "Total Operations": [
                stats.get("data_cleaning_count", 0),
                stats.get("eda_count", 0),
                stats.get("ai_assistant_count", 0),
                stats.get("sql_query_count", 0),
                stats.get("clustering_count", 0),
                stats.get("anomaly_detection_count", 0)
            ]
        })

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Analysis Activity - Bar Chart")

            bar_chart = px.bar(
                chart_df,
                x="Analysis Type",
                y="Total Operations",
                title="Analysis Operations Comparison",
                text="Total Operations"
            )

            st.plotly_chart(
                bar_chart,
                use_container_width=True
            )

        with col2:

            st.subheader("Analysis Distribution - Pie Chart")

            pie_df = chart_df[
                chart_df["Total Operations"] > 0
            ]

            if not pie_df.empty:

                pie_chart = px.pie(
                    pie_df,
                    names="Analysis Type",
                    values="Total Operations",
                    title="Distribution of Analytics Activities"
                )

                st.plotly_chart(
                    pie_chart,
                    use_container_width=True
                )

            else:

                st.info(
                    "No analysis activities available for visualization."
                )

    else:

        st.error(
            "Could not retrieve dashboard statistics."
        )

# ============================================================
# EXPORT ANALYSIS HISTORY
# ============================================================

st.markdown("---")
st.header("Export Analysis History")

if st.button("Prepare Analysis History Export"):

    history_data = get_analysis_history_data()

    if "error" not in history_data:

        history = history_data.get("history", [])

        if history:

            history_df = pd.DataFrame(history)

            csv_data = history_df.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Analysis History CSV",
                data=csv_data,
                file_name="copilot_analysis_history.csv",
                mime="text/csv"
            )

            st.success(
                "Analysis history export is ready!"
            )

        else:

            st.info(
                "No analysis history available to export."
            )

    else:

        st.error(
            history_data["error"]
        )

# ============================================================
# EXPORT ANALYSIS HISTORY TO EXCEL
# ============================================================

import io

st.markdown("---")
st.header("Export Analysis History to Excel")

if st.button("Prepare Excel Export"):

    history_data = get_analysis_history_data()

    if "error" not in history_data:

        history = history_data.get("history", [])

        if history:

            history_df = pd.DataFrame(history)

            excel_buffer = io.BytesIO()

            with pd.ExcelWriter(
                excel_buffer,
                engine="openpyxl"
            ) as writer:

                history_df.to_excel(
                    writer,
                    sheet_name="Analysis History",
                    index=False
                )

            excel_buffer.seek(0)

            st.download_button(
                label="Download Analysis History Excel",
                data=excel_buffer,
                file_name="copilot_analysis_history.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

            st.success(
                "Excel export is ready!"
            )

        else:

            st.info(
                "No analysis history available to export."
            )

    else:

        st.error(
            history_data["error"]
        )

# ============================================================
# EXPORT DASHBOARD STATISTICS AS PDF
# ============================================================

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet


st.markdown("---")
st.header("Export Dashboard as PDF")

if st.button("Prepare Dashboard PDF"):

    dashboard_data = get_dashboard_data()

    if "error" not in dashboard_data:

        stats = dashboard_data.get("dashboard", {})

        pdf_buffer = io.BytesIO()

        document = SimpleDocTemplate(
            pdf_buffer,
            pagesize=A4
        )

        styles = getSampleStyleSheet()

        elements = []

        elements.append(
            Paragraph(
                "Intelligent Data Analytics Copilot",
                styles["Title"]
            )
        )

        elements.append(
            Paragraph(
                "Analytics Dashboard Report",
                styles["Heading2"]
            )
        )

        elements.append(Spacer(1, 20))

        table_data = [
            ["Metric", "Total"],
            ["Total Datasets", stats.get("total_datasets", 0)],
            ["Total Analyses", stats.get("total_analyses", 0)],
            ["Data Cleaning", stats.get("data_cleaning_count", 0)],
            ["EDA", stats.get("eda_count", 0)],
            ["AI Assistant", stats.get("ai_assistant_count", 0)],
            ["SQL Queries", stats.get("sql_query_count", 0)],
            ["K-Means Clustering", stats.get("clustering_count", 0)],
            ["Anomaly Detection", stats.get("anomaly_detection_count", 0)]
        ]

        report_table = Table(
            table_data,
            colWidths=[280, 120]
        )

        report_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 1), (-1, -1), "CENTER"),
                ("PADDING", (0, 0), (-1, -1), 8)
            ])
        )

        elements.append(report_table)

        document.build(elements)

        pdf_buffer.seek(0)

        st.download_button(
            label="Download Dashboard PDF",
            data=pdf_buffer,
            file_name="copilot_dashboard_report.pdf",
            mime="application/pdf"
        )

        st.success("Dashboard PDF is ready!")

    else:

        st.error(dashboard_data["error"])

