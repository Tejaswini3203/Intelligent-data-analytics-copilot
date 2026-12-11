# Intelligent Data Analytics Copilot

## Project Overview

The Intelligent Data Analytics Copilot is an AI-powered data analytics application that combines Data Analytics, Machine Learning, and Generative AI.

It helps users upload datasets, clean data, perform exploratory data analysis, ask questions in natural language, generate SQL queries, and discover patterns using machine learning.

## Technologies Used

- Python
- Streamlit
- FastAPI
- SQLite
- Pandas and NumPy
- Plotly
- DuckDB
- Scikit-learn
- Google Gemini AI
- ReportLab

## Main Features

1. CSV and Excel dataset upload.
2. Dataset profiling.
3. Missing-value and duplicate analysis.
4. Automated data cleaning.
5. Exploratory Data Analysis.
6. AI-powered Data Assistant.
7. Natural Language to SQL.
8. K-Means clustering.
9. Isolation Forest anomaly detection.
10. Analytics dashboard.
11. Analysis history using SQLite.
12. CSV, Excel, and PDF report export.

## Project Structure

```text
Copilot Project/
├── app.py
├── backend/
│   └── main.py
├── modules/
│   ├── data_upload.py
│   ├── preprocessing.py
│   ├── eda.py
│   ├── ai_assistant.py
│   ├── query_engine.py
│   ├── ml_analytics.py
│   └── report_generator.py
├── database/
│   ├── db.py
│   └── copilot.db
├── data/
│   └── uploads/
├── assets/
│   └── style.css
├── reports/
├── utils/
├── requirements.txt
├── .env
└── README.md
```

## Installation

1. Install Python 3.12 or compatible Python version.
2. Clone or download the project.
3. Open the project folder in VS Code.
4. Create a virtual environment:

```bash
python -m venv venv
```

5. Activate the virtual environment on Windows:

```powershell
venv\Scripts\Activate.ps1
```

6. Install dependencies:

```bash
pip install -r requirements.txt
```

7. Configure your Gemini API key in `.env`:

```text
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key to a public repository.

## Running the Application

Start the FastAPI backend:

```bash
uvicorn backend.main:app --reload
```

Start Streamlit in a second terminal:

```bash
streamlit run app.py
```

## Accessing the Application

- Streamlit: http://localhost:8501
- FastAPI: http://127.0.0.1:8000
- API Documentation: http://127.0.0.1:8000/docs

## Database

SQLite is used to store dataset metadata and analysis history.

## Machine Learning Algorithms

- K-Means Clustering
- Isolation Forest

## AI Integration

Google Gemini is used for AI-powered dataset question answering and natural-language SQL generation.

## Report Generation

The application supports CSV, Excel, and PDF exports.

## Project Category

Data Analytics and Generative Artificial Intelligence