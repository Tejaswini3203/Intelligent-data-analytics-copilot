import duckdb
import pandas as pd
import os
import re
def generate_sql_query(df, question):
    """
    Convert natural-language questions into DuckDB SQL.
    Uses Gemini first and predefined fallbacks if Gemini
    is temporarily unavailable.
    """

    if df is None or df.empty:
        return None, "Please upload a dataset first."

    if not question or not question.strip():
        return None, "Please enter a question."

    if len(question) > 1000:
        return None, "Please keep your question under 1000 characters."

    # Get actual dataset column names
    columns = {str(col).lower(): str(col) for col in df.columns}

    def find_column(name):
        return columns.get(name.lower())

    # Fallback SQL for common analytics questions
    q = question.lower()

    city_col = find_column("City")
    spending_col = find_column("Spending")
    customer_col = find_column("Customer")

    if city_col and spending_col:
        if "average" in q and "city" in q:
            return (
                f'SELECT "{city_col}", '
                f'AVG("{spending_col}") AS average_spending '
                f'FROM uploaded_data '
                f'GROUP BY "{city_col}" '
                f'ORDER BY average_spending DESC',
                None
            )

        if ("total" in q or "sum" in q) and "city" in q:
            return (
                f'SELECT "{city_col}", '
                f'SUM("{spending_col}") AS total_spending '
                f'FROM uploaded_data '
                f'GROUP BY "{city_col}" '
                f'ORDER BY total_spending DESC',
                None
            )

        if ("highest" in q or "maximum" in q) and "spending" in q:
            return (
                f'SELECT * FROM uploaded_data '
                f'ORDER BY "{spending_col}" DESC LIMIT 1',
                None
            )

        if ("lowest" in q or "minimum" in q) and "spending" in q:
            return (
                f'SELECT * FROM uploaded_data '
                f'ORDER BY "{spending_col}" ASC LIMIT 1',
                None
            )

    if city_col and customer_col:
        if ("count" in q or "number" in q) and "city" in q:
            return (
                f'SELECT "{city_col}", '
                f'COUNT("{customer_col}") AS customer_count '
                f'FROM uploaded_data '
                f'GROUP BY "{city_col}" '
                f'ORDER BY customer_count DESC',
                None
            )

    if "total" in q and ("record" in q or "row" in q):
        return (
            "SELECT COUNT(*) AS total_records FROM uploaded_data",
            None
        )

    # Try Gemini for questions not covered by fallback rules
    api_key = get_gemini_api_key()

    if not api_key:
        return None, (
            "Gemini API key not found. Please configure "
            "GEMINI_API_KEY in Streamlit Cloud Secrets."
        )

    try:
        client = genai.Client(api_key=api_key)

        column_info = [
            f"{column}: {dtype}"
            for column, dtype in df.dtypes.items()
        ]

        prompt = f"""
Convert the user's question into one DuckDB SQL SELECT query.

Table name: uploaded_data
Available columns and data types: {column_info}

Rules:
- Generate only one SELECT query.
- Use only available columns.
- Never generate modification statements.
- Return SQL only, without Markdown.

User question: {question}
"""

        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        if not response.text:
            return None, "Gemini returned an empty SQL response."

        sql_query = response.text.strip()

        sql_query = re.sub(
            r"^```(?:sql)?\s*|\s*```$",
            "",
            sql_query,
            flags=re.IGNORECASE
        ).strip()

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
            return None, "Restricted SQL operation detected."

        return sql_query, None

    except Exception as error:
        return None, (
            "Gemini is temporarily unavailable, and this question "
            "does not match the built-in SQL fallback patterns. "
            f"Technical details: {str(error)}"
        )

def execute_sql_query(df, sql_query):
    """
    Safely execute one SELECT query using DuckDB.
    """

    if df is None or df.empty:
        return None, "No dataset available. Please upload a dataset first."

    if not sql_query or not sql_query.strip():
        return None, "Please enter a SQL query."

    connection = None

    try:
        connection = duckdb.connect(database=":memory:")

        connection.execute("SET enable_external_access = false")
        connection.execute("SET lock_configuration = true")

        connection.register("uploaded_data", df)

        statements = [
            statement.strip()
            for statement in sql_query.strip().split(";")
            if statement.strip()
        ]

        if len(statements) != 1:
            return None, "Only one SQL statement is allowed."

        query = statements[0]

        if not re.match(r"^SELECT\b", query, re.IGNORECASE):
            return None, "Only SELECT queries are allowed."

        forbidden = re.search(
            r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|"
            r"TRUNCATE|COPY|ATTACH|DETACH|INSTALL|LOAD|"
            r"EXPORT|IMPORT|CALL|PRAGMA|SET|RESET)\b",
            query,
            re.IGNORECASE
        )

        if forbidden:
            return None, "Restricted SQL operation detected."

        result = connection.execute(query).fetchdf()

        return result, None

    except Exception as error:
        return None, f"SQL execution error: {str(error)}"

    finally:
        if connection is not None:
            connection.close()
