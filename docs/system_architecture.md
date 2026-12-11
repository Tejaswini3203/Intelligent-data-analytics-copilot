
# System Architecture – Intelligent Data Analytics Copilot

## 1. Project Overview

The Intelligent Data Analytics Copilot is a web-based application that combines Data Analytics, Machine Learning, and Generative AI to simplify data analysis.

## 2. Architecture Components

### Frontend
- Streamlit
- Interactive dashboard
- Data upload interface
- Charts and visualizations
- CSV, Excel, and PDF exports

### Backend
- FastAPI
- REST API endpoints
- Request handling
- Integration between frontend and analytics modules

### Data Processing
- Pandas
- NumPy
- Data cleaning
- Missing value handling
- Duplicate detection

### Exploratory Data Analysis
- Plotly visualizations
- Histograms
- Scatter plots
- Correlation heatmaps

### Generative AI
- Google Gemini API
- AI-powered data assistant
- Natural language questions
- Natural language to SQL

### Machine Learning
- K-Means Clustering
- Isolation Forest Anomaly Detection
- Scikit-learn

### Database
- SQLite
- Dataset information
- Analysis history

### Query Engine
- DuckDB
- SQL query execution

## 3. Architecture Flow

User → Streamlit Frontend → FastAPI Backend → Data Processing and Analytics → SQLite Database → Dashboard and Reports

## 4. Technologies Used

Python, Streamlit, FastAPI, Pandas, NumPy, Plotly, Google Gemini, DuckDB, SQLite, Scikit-learn, and ReportLab.



## 5. System Architecture Flowchart

```mermaid
flowchart TD
    A[User] --> B[Streamlit Frontend]
    B --> C[FastAPI Backend]

    C --> D[Data Upload and Preprocessing]
    C --> E[Exploratory Data Analysis]
    C --> F[AI Data Assistant]
    C --> G[Natural Language SQL]
    C --> H[Machine Learning]

    F --> I[Google Gemini AI]
    G --> J[DuckDB]
    H --> K[K-Means Clustering]
    H --> L[Isolation Forest]

    D --> M[SQLite Database]
    E --> M
    F --> M
    G --> M
    H --> M

    M --> N[Analytics Dashboard]
    N --> O[Charts and Visualizations]
    N --> P[CSV Export]
    N --> Q[Excel Export]
    N --> R[PDF Export]
```

