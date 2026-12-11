
import duckdb
import pandas as pd
import os
import re

from pathlib import Path
from dotenv import load_dotenv
from google import genai


# Load Gemini API key
PROJECT_ROOT = Path(__file__).resolve().parent.parent

load_dotenv(
    dotenv_path=PROJECT_ROOT / ".env",
    override=False
)


def get_gemini_api_key():
    """Read Gemini API key from Streamlit secrets or local .env."""

    try:
        import streamlit as st

        api_key = st.secrets.get("GEMINI_API_KEY")

        if api_key:
            return str(api_key).strip()

    except Exception:
        pass

    return os.getenv("GEMINI_API_KEY", "").strip()


def generate_sql_query(df, question):
    """
    Convert a natural-language question into SQL
    using Gemini AI.
    """

    api_key = get_gemini_api_key()

    if not api_key:
        return None, "Gemini API key not found. Check your .env file."

    if df is None or df.empty:
        return None, "Please upload a dataset first."

    if not question or not question.strip():
        return None, "Please enter a question."

    if len(question) > 1000:
        return None, "Please keep your question under 1000 characters."

    try:
        client = genai.Client(api_key=api_key)

        columns = [
            f"{column}: {dtype}"
            for column, dtype in df.dtypes.items()
        ]

        prompt = f"""
You are a SQL query generation assistant.

Convert the user's question into one DuckDB SQL SELECT query.

Dataset table name: uploaded_data

Available columns and data types:
{columns}

Rules:
1. Generate only one SELECT query.
2. Use only the columns listed above.
3. Do not generate INSERT, UPDATE, DELETE, DROP,
   ALTER, CREATE, or other modification statements.
4. Do not use multiple SQL statements.
5. Return only SQL code, without Markdown formatting.
6. Do not invent column names.

User question:
{question}
"""

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        sql_query = response.text.strip()

        # Remove Markdown code fences if present
        sql_query = re.sub(
            r"^```(?:sql)?\s*|\s*```$",
            "",
            sql_query,
            flags=re.IGNORECASE
        ).strip()

        # Basic safety validation
        if not re.match(r"^SELECT\b", sql_query, re.IGNORECASE):
            return None, "Only SELECT queries are allowed."

        if ";" in sql_query.rstrip(";"):
            return None, "Multiple SQL statements are not allowed."

        forbidden = re.search(
            r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
            r"TRUNCATE|COPY|ATTACH|DETACH|INSTALL|LOAD|"
            r"EXPORT|IMPORT|CALL|PRAGMA|SET|RESET)\b",
            sql_query,
            re.IGNORECASE
        )

        if forbidden:
            return None, "The generated query contains a restricted SQL operation."

        return sql_query, None

    except Exception as error:
        return None, f"SQL generation error: {str(error)}"


def execute_sql_query(df, sql_query):
    """
    Safely execute a read-only SELECT query
    on the uploaded DataFrame using DuckDB.
    """

    if df is None or df.empty:
        return None, "No dataset available. Please upload a dataset first."

    if not sql_query or not sql_query.strip():
        return None, "Please enter a SQL query."

    try:
        connection = duckdb.connect(database=":memory:")

        connection.execute("SET enable_external_access = false")
        connection.execute("SET lock_configuration = true")

        connection.register("uploaded_data", df)

        # Execute only one SELECT statement
        statements = [
            statement.strip()
            for statement in sql_query.strip().split(";")
            if statement.strip()
        ]

        if len(statements) != 1:
            connection.close()
            return None, "Only one SQL statement is allowed."

        query = statements[0]

        if not re.match(r"^SELECT\b", query, re.IGNORECASE):
            connection.close()
            return None, "Only SELECT queries are allowed."

        result = connection.execute(query).fetchdf()

        connection.close()

        return result, None

    except Exception as error:
        return None, f"SQL execution error: {str(error)}"
