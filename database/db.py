
import sqlite3
import os

# Database location
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "database",
    "copilot.db"
)


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    return connection


# --------------------------------------------------
# CREATE DATABASE TABLES
# --------------------------------------------------

def initialize_database():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Dataset information table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS datasets (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                filename TEXT NOT NULL,

                total_rows INTEGER,

                total_columns INTEGER,

                upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                file_type TEXT

            )
        """)

        # Analysis history table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                dataset_id INTEGER,

                analysis_type TEXT,

                description TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (dataset_id)
                REFERENCES datasets(id)

            )
        """)

        connection.commit()

    finally:

        connection.close()


# --------------------------------------------------
# SAVE DATASET INFORMATION
# --------------------------------------------------

def save_dataset_info(
    filename,
    total_rows,
    total_columns,
    file_type
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO datasets (
                filename,
                total_rows,
                total_columns,
                file_type
            )
            VALUES (?, ?, ?, ?)
        """, (
            filename,
            total_rows,
            total_columns,
            file_type
        ))

        dataset_id = cursor.lastrowid

        connection.commit()

        return dataset_id

    finally:

        connection.close()


# --------------------------------------------------
# GET ALL DATASETS
# --------------------------------------------------

def get_all_datasets():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM datasets
            ORDER BY upload_date DESC
        """)

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

        return records

    finally:

        connection.close()


# --------------------------------------------------
# SAVE ANALYSIS HISTORY
# --------------------------------------------------

def save_analysis_history(
    dataset_id,
    analysis_type,
    description
):

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO analysis_history (
                dataset_id,
                analysis_type,
                description
            )
            VALUES (?, ?, ?)
        """, (
            dataset_id,
            analysis_type,
            description
        ))

        connection.commit()

    finally:

        connection.close()


# --------------------------------------------------
# GET ANALYSIS HISTORY
# --------------------------------------------------

def get_analysis_history():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT * FROM analysis_history
            ORDER BY created_at DESC
        """)

        records = [
            dict(row)
            for row in cursor.fetchall()
        ]

        return records

    finally:

        connection.close()


# --------------------------------------------------
# GET DASHBOARD STATISTICS
# --------------------------------------------------

def get_dashboard_statistics():

    connection = get_connection()

    try:

        cursor = connection.cursor()

        # Total datasets
        cursor.execute("""
            SELECT COUNT(*) AS total_datasets
            FROM datasets
        """)

        total_datasets = cursor.fetchone()["total_datasets"]

        # Total analyses
        cursor.execute("""
            SELECT COUNT(*) AS total_analyses
            FROM analysis_history
        """)

        total_analyses = cursor.fetchone()["total_analyses"]

        # Analysis counts by type
        cursor.execute("""
            SELECT
                analysis_type,
                COUNT(*) AS total
            FROM analysis_history
            GROUP BY analysis_type
        """)

        analysis_counts = {
            row["analysis_type"]: row["total"]
            for row in cursor.fetchall()
        }

        # Prepare dashboard statistics
        statistics = {
            "total_datasets": total_datasets,
            "total_analyses": total_analyses,

            "data_cleaning_count": analysis_counts.get(
                "Data Cleaning", 0
            ),

            "eda_count": analysis_counts.get(
                "Exploratory Data Analysis", 0
            ),

            "ai_assistant_count": analysis_counts.get(
                "AI Assistant", 0
            ),

            "sql_query_count": analysis_counts.get(
                "Natural Language SQL", 0
            ),

            "clustering_count": analysis_counts.get(
                "K-Means Clustering", 0
            ),

            "anomaly_detection_count": analysis_counts.get(
                "Anomaly Detection", 0
            ),

            "analysis_breakdown": analysis_counts
        }

        return statistics

    finally:

        connection.close()


# --------------------------------------------------
# END OF DATABASE MODULE
# --------------------------------------------------
