
import pandas as pd
import numpy as np

from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler


# --------------------------------------------------
# PREPARE NUMERICAL DATA
# --------------------------------------------------

def prepare_numeric_data(df):

    try:
        if df is None or df.empty:
            return None, None, "Dataset is empty."

        numeric_df = df.select_dtypes(include="number").copy()

        # Remove columns containing only missing values
        numeric_df = numeric_df.dropna(axis=1, how="all")

        if numeric_df.empty:
            return None, None, "No usable numerical columns found."

        # Replace infinite values with missing values
        numeric_df = numeric_df.replace(
            [np.inf, -np.inf],
            np.nan
        )

        # Impute missing numerical values using median
        imputer = SimpleImputer(strategy="median")
        imputed_data = imputer.fit_transform(numeric_df)

        # Scale features
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(imputed_data)

        return scaled_data, numeric_df.columns.tolist(), None

    except Exception as error:
        return None, None, str(error)


# --------------------------------------------------
# K-MEANS CLUSTERING
# --------------------------------------------------

def perform_clustering(df, n_clusters=3):

    try:
        if df is None or df.empty:
            return None, "Dataset is empty."

        if len(df) < 2:
            return None, "At least two records are required."

        if n_clusters < 2 or n_clusters > len(df):
            return None, "Invalid number of clusters."

        # Prepare numerical features
        scaled_data, numeric_columns, error = prepare_numeric_data(df)

        if error:
            return None, error

        if len(numeric_columns) == 0:
            return None, "No numerical columns available."

        # Apply K-Means
        model = KMeans(
            n_clusters=n_clusters,
            random_state=42,
            n_init=10
        )

        cluster_labels = model.fit_predict(scaled_data)

        # Add cluster labels to original dataset
        result_df = df.copy()
        result_df["Cluster"] = cluster_labels

        # Generate cluster summary
        cluster_summary = (
            result_df.groupby("Cluster")
            .size()
            .reset_index(name="Number of Records")
        )

        result = {
            "results": result_df,
            "summary": cluster_summary,
            "numeric_columns": numeric_columns
        }

        return result, None

    except Exception as error:
        return None, f"Clustering failed: {str(error)}"


# --------------------------------------------------
# ISOLATION FOREST ANOMALY DETECTION
# --------------------------------------------------

def detect_anomalies(df, contamination=0.1):

    try:
        if df is None or df.empty:
            return None, "Dataset is empty."

        if len(df) < 3:
            return None, "At least three records are required."

        if not 0 < contamination <= 0.5:
            return None, "Contamination must be between 0 and 0.5."

        # Prepare numerical features
        scaled_data, numeric_columns, error = prepare_numeric_data(df)

        if error:
            return None, error

        if len(numeric_columns) == 0:
            return None, "No numerical columns available."

        # Initialize Isolation Forest
        model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100
        )

        # Predict anomalies
        predictions = model.fit_predict(scaled_data)

        # Calculate anomaly scores
        anomaly_scores = model.decision_function(scaled_data)

        # Add results to original dataset
        result_df = df.copy()

        result_df["Anomaly Status"] = np.where(
            predictions == -1,
            "Anomaly",
            "Normal"
        )

        result_df["Anomaly Score"] = anomaly_scores

        # Generate summary
        total_records = len(result_df)

        normal_records = int(
            (predictions == 1).sum()
        )

        anomalies_detected = int(
            (predictions == -1).sum()
        )

        anomaly_summary = {
            "Total Records": total_records,
            "Normal Records": normal_records,
            "Anomalies Detected": anomalies_detected
        }

        result = {
            "results": result_df,
            "summary": anomaly_summary,
            "numeric_columns": numeric_columns
        }

        return result, None

    except Exception as error:
        return None, f"Anomaly detection failed: {str(error)}"


# --------------------------------------------------
# END OF MACHINE LEARNING MODULE
# --------------------------------------------------
