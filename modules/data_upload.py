
import pandas as pd
import streamlit as st
from io import BytesIO


def load_dataset(uploaded_file):
    """
    Load CSV or Excel files into a Pandas DataFrame.
    """

    if uploaded_file is None:
        return None

    file_name = uploaded_file.name.lower()

    try:
        file_bytes = uploaded_file.getvalue()

        if file_name.endswith(".csv"):
            try:
                df = pd.read_csv(BytesIO(file_bytes), encoding="utf-8")
            except UnicodeDecodeError:
                df = pd.read_csv(BytesIO(file_bytes), encoding="latin-1")

        elif file_name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(BytesIO(file_bytes))

        else:
            st.error("Unsupported file format. Please upload CSV or Excel.")
            return None

        if df.empty:
            st.warning("The uploaded file contains no data.")
            return None

        return df

    except Exception as error:
        st.error(f"Error loading dataset: {error}")
        return None


def dataset_profile(df):
    """
    Generate basic information about a dataset.
    """

    profile = {
        "Rows": df.shape[0],
        "Columns": df.shape[1],
        "Duplicate Rows": int(df.duplicated().sum()),
        "Missing Values": int(df.isnull().sum().sum()),
        "Memory Usage (MB)": round(
            df.memory_usage(deep=True).sum() / (1024 * 1024), 2
        )
    }

    return profile


def missing_values_report(df):
    """
    Generate a missing-value report for every column.
    """

    report = pd.DataFrame({
        "Column": df.columns,
        "Missing Values": df.isnull().sum().values,
        "Missing Percentage": (
            df.isnull().mean().values * 100
        ).round(2),
        "Data Type": df.dtypes.astype(str).values
    })

    return report.sort_values(
        by="Missing Values",
        ascending=False
    )
