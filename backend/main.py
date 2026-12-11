
# ============================================================
# INTELLIGENT DATA ANALYTICS COPILOT
# FASTAPI BACKEND
# ============================================================

from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
import numpy as np
import io
import json
import os

# ------------------------------------------------------------
# IMPORT PROJECT MODULES
# ------------------------------------------------------------

from modules.preprocessing import clean_dataset

from modules.ai_assistant import ask_ai_about_dataset

from modules.query_engine import (
    generate_sql_query,
    execute_sql_query
)

from modules.ml_analytics import (
    perform_clustering,
    detect_anomalies
)

from database.db import (
    initialize_database,
    save_dataset_info,
    get_all_datasets,
    save_analysis_history,
    get_analysis_history,
    get_dashboard_statistics
)


# ------------------------------------------------------------
# INITIALIZE FASTAPI APPLICATION
# ------------------------------------------------------------

app = FastAPI(
    title="Intelligent Data Analytics Copilot API",
    description=(
        "An AI-powered data analytics platform "
        "with data cleaning, EDA, AI assistance, "
        "SQL queries, clustering and anomaly detection."
    ),
    version="1.0.0"
)

# Initialize SQLite database
initialize_database()


# ------------------------------------------------------------
# READ CSV AND EXCEL DATASETS
# ------------------------------------------------------------

def read_dataset(filename, contents):

    file_extension = os.path.splitext(filename)[1].lower()

    try:

        if file_extension == ".csv":

            try:
                df = pd.read_csv(
                    io.BytesIO(contents),
                    encoding="utf-8"
                )

            except UnicodeDecodeError:

                df = pd.read_csv(
                    io.BytesIO(contents),
                    encoding="latin-1"
                )

        elif file_extension in [".xlsx", ".xls"]:

            df = pd.read_excel(
                io.BytesIO(contents)
            )

        else:

            raise HTTPException(
                status_code=400,
                detail="Only CSV and Excel files are supported."
            )

        if df.empty:

            raise HTTPException(
                status_code=400,
                detail="The uploaded dataset is empty."
            )

        return df

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=f"Could not read dataset: {str(error)}"
        )


# ------------------------------------------------------------
# CONVERT RESULTS INTO JSON-SAFE DATA
# ------------------------------------------------------------

def make_json_safe(data):

    if isinstance(data, pd.DataFrame):

        return json.loads(
            data.to_json(
                orient="records",
                date_format="iso"
            )
        )

    if isinstance(data, pd.Series):

        return json.loads(
            data.to_json(
                date_format="iso"
            )
        )

    if isinstance(data, dict):

        return json.loads(
            json.dumps(
                data,
                default=str
            )
        )

    if isinstance(data, (list, tuple)):

        return json.loads(
            json.dumps(
                data,
                default=str
            )
        )

    return json.loads(
        json.dumps(
            data,
            default=str
        )
    )


# ------------------------------------------------------------
# SAVE ANALYSIS ACTIVITY IN SQLITE DATABASE
# ------------------------------------------------------------

def record_analysis(
    df,
    filename,
    analysis_type,
    description
):

    file_type = os.path.splitext(filename)[1].replace(".", "").lower()

    dataset_id = save_dataset_info(
        filename=filename,
        total_rows=len(df),
        total_columns=len(df.columns),
        file_type=file_type
    )

    save_analysis_history(
        dataset_id=dataset_id,
        analysis_type=analysis_type,
        description=description
    )

    return dataset_id


# ============================================================
# BASIC API ENDPOINTS
# ============================================================

# ------------------------------------------------------------
# ROOT ENDPOINT
# ------------------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to Intelligent Data Analytics Copilot API",
        "status": "Running",
        "version": "1.0.0"
    }


# ------------------------------------------------------------
# HEALTH CHECK ENDPOINT
# ------------------------------------------------------------

@app.get("/health")
def health_check():

    return {
        "status": "Healthy",
        "message": "Backend is running successfully."
    }


# ============================================================
# STREAMLIT FRONTEND RECORDING APIs
# ============================================================

@app.post("/frontend/datasets")
def register_frontend_dataset(payload: dict):
    """Register dataset metadata sent by the Streamlit frontend."""

    try:
        filename = str(payload.get("filename", "")).strip()
        if not filename:
            raise HTTPException(status_code=400, detail="Filename is required.")

        total_rows = int(payload.get("total_rows", 0))
        total_columns = int(payload.get("total_columns", 0))
        if total_rows < 0 or total_columns < 0:
            raise HTTPException(status_code=400, detail="Dataset dimensions cannot be negative.")

        file_type = str(payload.get("file_type", "")).strip().lower()
        if not file_type:
            file_type = os.path.splitext(filename)[1].replace(".", "").lower()

        dataset_id = save_dataset_info(
            filename=filename,
            total_rows=total_rows,
            total_columns=total_columns,
            file_type=file_type
        )

        return {
            "message": "Dataset registered successfully",
            "dataset_id": dataset_id
        }

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Dataset registration error: {str(error)}")


@app.post("/frontend/analysis")
def record_frontend_analysis(payload: dict):
    """Record an analysis performed by the Streamlit frontend."""

    try:
        dataset_id = int(payload.get("dataset_id", 0))
        analysis_type = str(payload.get("analysis_type", "")).strip()
        description = str(payload.get("description", "")).strip()

        if dataset_id <= 0:
            raise HTTPException(status_code=400, detail="A valid dataset_id is required.")
        if not analysis_type:
            raise HTTPException(status_code=400, detail="Analysis type is required.")
        if not description:
            description = f"{analysis_type} completed successfully."

        save_analysis_history(
            dataset_id=dataset_id,
            analysis_type=analysis_type,
            description=description
        )

        return {"message": "Analysis activity recorded successfully"}

    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Analysis recording error: {str(error)}")


# ============================================================
# DATASET PROFILE API
# ============================================================

@app.post("/dataset/profile")
async def dataset_profile_api(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        missing_values = df.isnull().sum()

        missing_report = {
            column: int(count)
            for column, count in missing_values.items()
        }

        duplicate_rows = int(
            df.duplicated().sum()
        )

        profile = {
            "filename": file.filename,
            "total_rows": int(len(df)),
            "total_columns": int(len(df.columns)),
            "column_names": df.columns.tolist(),
            "data_types": {
                column: str(dtype)
                for column, dtype in df.dtypes.items()
            },
            "missing_values": missing_report,
            "total_missing_values": int(
                df.isnull().sum().sum()
            ),
            "duplicate_rows": duplicate_rows,
            "memory_usage": int(
                df.memory_usage(deep=True).sum()
            )
        }

        # Save dataset metadata
        dataset_id = save_dataset_info(
            filename=file.filename,
            total_rows=len(df),
            total_columns=len(df.columns),
            file_type=os.path.splitext(
                file.filename
            )[1].replace(".", "").lower()
        )

        return {
            "message": "Dataset profile generated successfully",
            "dataset_id": dataset_id,
            "profile": profile
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Dataset profiling error: {str(error)}"
        )


# ============================================================
# DATA CLEANING API
# ============================================================

@app.post("/dataset/clean")
async def dataset_clean_api(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        original_rows = len(df)

        original_missing = int(
            df.isnull().sum().sum()
        )

        # Clean dataset
        cleaned_df, summary = clean_dataset(
            df,
            remove_duplicates=True,
            numeric_strategy="median",
            categorical_strategy="mode"
        )

        cleaned_rows = len(cleaned_df)

        remaining_missing = int(
            cleaned_df.isnull().sum().sum()
        )

        # Save cleaning activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="Data Cleaning",
            description=(
                f"Cleaning completed. "
                f"Original rows: {original_rows}. "
                f"Cleaned rows: {cleaned_rows}. "
                f"Original missing values: {original_missing}. "
                f"Remaining missing values: {remaining_missing}. "
                f"Summary: {summary}"
            )
        )

        return {
            "message": "Data cleaning completed successfully",
            "dataset_id": dataset_id,
            "original_rows": original_rows,
            "cleaned_rows": cleaned_rows,
            "original_missing_values": original_missing,
            "remaining_missing_values": remaining_missing,
            "cleaning_summary": make_json_safe(summary),
            "cleaned_data": make_json_safe(cleaned_df)
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Data cleaning error: {str(error)}"
        )


# ============================================================
# EXPLORATORY DATA ANALYSIS API
# ============================================================

@app.post("/dataset/eda")
async def dataset_eda(
    file: UploadFile = File(...)
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a file."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    numeric_df = df.select_dtypes(
        include="number"
    )

    if numeric_df.empty:

        raise HTTPException(
            status_code=400,
            detail="No numerical columns found for EDA."
        )

    try:

        summary = numeric_df.describe()

        statistics = json.loads(
            summary.to_json()
        )

        # Save EDA activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="Exploratory Data Analysis",
            description=(
                f"EDA completed successfully. "
                f"Analyzed {len(numeric_df.columns)} numerical columns."
            )
        )

        return {
            "message": "EDA completed successfully",
            "dataset_id": dataset_id,
            "numeric_columns": numeric_df.columns.tolist(),
            "statistics": statistics
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"EDA error: {str(error)}"
        )


# ============================================================
# AI DATA ASSISTANT API
# ============================================================

@app.post("/dataset/ask-ai")
async def ask_ai_api(
    file: UploadFile = File(...),
    question: str = ""
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    if not question.strip():

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        # Generate AI response
        answer = ask_ai_about_dataset(
            df,
            question
        )

        if (
            not answer
            or "Unable to generate an AI response" in answer
        ):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini AI is temporarily unavailable. "
                    "Please try again later."
                )
            )

        # Save AI activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="AI Assistant",
            description=(
                f"AI answered the question: {question}"
            )
        )

        return {
            "message": "AI response generated successfully",
            "dataset_id": dataset_id,
            "question": question,
            "answer": answer
        }

    except HTTPException:
        raise

    except Exception as error:

        error_text = str(error)

        if (
            "503" in error_text
            or "UNAVAILABLE" in error_text
        ):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini is temporarily overloaded. "
                    "Please retry later."
                )
            )

        raise HTTPException(
            status_code=500,
            detail=f"AI assistant error: {error_text}"
        )


# ============================================================
# NATURAL LANGUAGE SQL API
# ============================================================

@app.post("/dataset/query")
async def dataset_query_api(
    file: UploadFile = File(...),
    question: str = ""
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    if not question.strip():

        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        # Generate SQL using Gemini
        generated = generate_sql_query(
            df,
            question
        )

        if isinstance(generated, tuple):

            sql_query, generation_error = generated

            if generation_error:

                error_text = str(generation_error)

                if (
                    "503" in error_text
                    or "UNAVAILABLE" in error_text
                ):

                    raise HTTPException(
                        status_code=503,
                        detail=(
                            "Gemini is temporarily overloaded. "
                            "Please retry later."
                        )
                    )

                raise HTTPException(
                    status_code=400,
                    detail=error_text
                )

        else:

            sql_query = generated

        if (
            not sql_query
            or not isinstance(sql_query, str)
        ):

            raise HTTPException(
                status_code=400,
                detail="Could not generate a valid SQL query."
            )

        # Execute SQL using DuckDB
        result, execution_error = execute_sql_query(
            df,
            sql_query
        )

        if execution_error:

            raise HTTPException(
                status_code=400,
                detail=str(execution_error)
            )

        if result is None:

            raise HTTPException(
                status_code=400,
                detail="SQL query returned no result."
            )

        result_data = json.loads(
            result.to_json(
                orient="records",
                date_format="iso"
            )
        )

        # Save SQL activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="Natural Language SQL",
            description=(
                f"Question: {question} | "
                f"SQL: {sql_query}"
            )
        )

        return {
            "message": "SQL query executed successfully",
            "dataset_id": dataset_id,
            "question": question,
            "generated_sql": sql_query,
            "results": result_data
        }

    except HTTPException:
        raise

    except Exception as error:

        error_text = str(error)

        if (
            "503" in error_text
            or "UNAVAILABLE" in error_text
        ):

            raise HTTPException(
                status_code=503,
                detail=(
                    "Gemini is temporarily overloaded. "
                    "Please retry later."
                )
            )

        raise HTTPException(
            status_code=500,
            detail=f"SQL query error: {error_text}"
        )


# ============================================================
# K-MEANS CLUSTERING API
# ============================================================

@app.post("/dataset/clustering")
async def clustering_api(
    file: UploadFile = File(...),
    n_clusters: int = 3
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    if n_clusters < 2:

        raise HTTPException(
            status_code=400,
            detail="Number of clusters must be at least 2."
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        result, error = perform_clustering(
            df,
            n_clusters=n_clusters
        )

        if error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        clustered_data = make_json_safe(
            result["results"]
        )

        cluster_summary = make_json_safe(
            result["summary"]
        )

        # Save clustering activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="K-Means Clustering",
            description=(
                f"K-Means clustering completed successfully "
                f"with {n_clusters} clusters."
            )
        )

        return {
            "message": "Clustering completed successfully",
            "dataset_id": dataset_id,
            "number_of_clusters": n_clusters,
            "numeric_columns": result["numeric_columns"],
            "cluster_summary": cluster_summary,
            "clustered_data": clustered_data
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Clustering error: {str(error)}"
        )


# ============================================================
# ISOLATION FOREST ANOMALY DETECTION API
# ============================================================

@app.post("/dataset/anomalies")
async def anomaly_detection_api(
    file: UploadFile = File(...),
    contamination: float = 0.1
):

    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="Please upload a valid file."
        )

    if not 0 < contamination <= 0.5:

        raise HTTPException(
            status_code=400,
            detail=(
                "Contamination must be greater than 0 "
                "and at most 0.5."
            )
        )

    contents = await file.read()

    df = read_dataset(
        file.filename,
        contents
    )

    try:

        result, error = detect_anomalies(
            df,
            contamination=contamination
        )

        if error:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        anomaly_data = make_json_safe(
            result["results"]
        )

        anomaly_summary = make_json_safe(
            result["summary"]
        )

        # Save anomaly detection activity
        dataset_id = record_analysis(
            df=df,
            filename=file.filename,
            analysis_type="Anomaly Detection",
            description=(
                f"Isolation Forest anomaly detection completed. "
                f"Contamination: {contamination}."
            )
        )

        return {
            "message": "Anomaly detection completed successfully",
            "dataset_id": dataset_id,
            "contamination": contamination,
            "numeric_columns": result["numeric_columns"],
            "anomaly_summary": anomaly_summary,
            "anomaly_data": anomaly_data
        }

    except HTTPException:
        raise

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Anomaly detection error: {str(error)}"
        )


# ============================================================
# GET ALL SAVED DATASETS API
# ============================================================

@app.get("/datasets")
def get_datasets_api():

    try:

        datasets = get_all_datasets()

        return {
            "message": "Datasets retrieved successfully",
            "total_datasets": len(datasets),
            "datasets": datasets
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Could not retrieve datasets: {str(error)}"
            )
        )


# ============================================================
# GET ANALYSIS HISTORY API
# ============================================================

@app.get("/analysis-history")
def analysis_history_api():

    try:

        history = get_analysis_history()

        return {
            "message": "Analysis history retrieved successfully",
            "total_records": len(history),
            "history": history
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=(
                f"Could not retrieve analysis history: {str(error)}"
            )
        )

# ------------------------------------------------------------
# DASHBOARD STATISTICS API
# ------------------------------------------------------------

@app.get("/dashboard")
def dashboard_api():

    try:

        statistics = get_dashboard_statistics()

        return {
            "message": "Dashboard statistics retrieved successfully",
            "dashboard": statistics
        }

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Dashboard error: {str(error)}"
        )


# ============================================================
# END OF APPLICATION
# ============================================================
