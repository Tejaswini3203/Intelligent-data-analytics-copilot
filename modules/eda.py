
import pandas as pd
import plotly.express as px


def get_numeric_columns(df):
    """Return numerical columns in the dataset."""
    return df.select_dtypes(include="number").columns.tolist()


def get_categorical_columns(df):
    """Return categorical and text columns."""
    return df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()


def create_histogram(df, column):
    """Display the distribution of a numerical column."""

    if column not in df.columns:
        raise ValueError("Selected column does not exist.")

    return px.histogram(
        df,
        x=column,
        title=f"Distribution of {column}",
        color_discrete_sequence=["#4F46E5"],
        template="plotly_white"
    )


def create_category_chart(df, column):
    """Display the most frequent categories."""

    if column not in df.columns:
        raise ValueError("Selected column does not exist.")

    counts = (
        df[column]
        .fillna("Missing")
        .astype(str)
        .value_counts()
        .head(15)
        .reset_index()
    )

    counts.columns = [column, "Count"]

    return px.bar(
        counts,
        x=column,
        y="Count",
        title=f"Top Categories in {column}",
        color_discrete_sequence=["#6366F1"],
        template="plotly_white"
    )


def create_scatter_plot(df, x_column, y_column):
    """Explore the relationship between two numerical columns."""

    if x_column not in df.columns or y_column not in df.columns:
        raise ValueError("Selected column does not exist.")

    return px.scatter(
        df,
        x=x_column,
        y=y_column,
        title=f"{x_column} vs {y_column}",
        color_discrete_sequence=["#4F46E5"],
        template="plotly_white"
    )


def create_correlation_heatmap(df):
    """Create a correlation heatmap for numerical columns."""

    numeric_df = df.select_dtypes(include="number")

    if numeric_df.shape[1] < 2:
        return None

    correlation = numeric_df.corr()

    return px.imshow(
        correlation,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Numerical Feature Correlation",
        aspect="auto",
        template="plotly_white"
    )
