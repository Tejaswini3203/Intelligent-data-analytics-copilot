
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
