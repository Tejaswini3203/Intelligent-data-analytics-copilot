
# User Manual
## Intelligent Data Analytics Copilot

### 1. Introduction
The Intelligent Data Analytics Copilot helps users analyze datasets using Data Analytics, Machine Learning, and Generative AI.

### 2. Starting the Application

Open PowerShell in the project directory.

Activate the virtual environment:

```powershell
.\venv\Scripts\Activate.ps1
```

Start the FastAPI backend:

```powershell
uvicorn backend.main:app --reload
```

Open another PowerShell terminal and activate the virtual environment again.

Start the Streamlit frontend:

```powershell
streamlit run app.py
```

### 3. Uploading a Dataset
1. Open the application in your browser.
2. Select a CSV or Excel file.
3. Upload the dataset.
4. View dataset information and statistics.

### 4. Data Cleaning
1. Open the data cleaning section.
2. Review missing values and duplicate records.
3. Select the cleaning options.
4. Run data cleaning.
5. Review the cleaned dataset.

### 5. Exploratory Data Analysis
1. Open the EDA section.
2. Select the columns for analysis.
3. Generate charts and visualizations.
4. Review the results.

### 6. AI Data Assistant
1. Open the AI Assistant section.
2. Enter a question about the uploaded dataset.
3. Submit the question.
4. Review the AI-generated response.

### 7. Natural Language SQL
1. Open the SQL query section.
2. Enter a question in normal English.
3. Generate the SQL query.
4. Review and execute the query results.

### 8. Machine Learning
- Use K-Means Clustering to identify groups in the dataset.
- Use Isolation Forest to detect unusual records.

### 9. Reports and Exports
- Generate PDF reports.
- Export analysis history to CSV.
- Export dashboard information to Excel.

### 10. Backend API
Open the following address to explore the API:

http://127.0.0.1:8000/docs
