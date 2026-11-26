
# DataLab – CSV Data Analysis Web Application

DataLab is a web-based CSV data analysis application built with Python and Flask. It allows users to upload CSV datasets, explore data, view statistical summaries, and generate visualisations through a simple web interface.

## Features

- User registration and login
- Upload CSV datasets
- Preview uploaded datasets in table format
- Clean datasets by removing missing values and duplicate records
- Generate statistical summaries
- Create data visualisations
- Select dataset columns for visualisation
- Generate line, scatter, and bar charts

## Technologies Used

- Python
- Flask
- Pandas
- Matplotlib
- SQLite
- HTML5
- CSS3
- Bootstrap 5
- Jinja2

## Project Structure

```text
DataLab-CSV-Analysis/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── data.html
│   └── visualization.html
│
├── static/
│   └── style.css
│
└── uploads/
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/DataLab-CSV-Analysis.git
```

### 2. Open the project folder

```bash
cd DataLab-CSV-Analysis
```

### 3. Create a virtual environment

```bash
python -m venv env
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.\env\Scripts\Activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

## How to Use

1. Open the application in your browser.
2. Create an account.
3. Log in to the application.
4. Upload a CSV dataset.
5. View the uploaded dataset.
6. Explore the statistical summary.
7. Navigate to the visualisation page.
8. Select the columns you want to analyse.
9. Choose a graph type and generate your visualisation.

## Data Processing

The application uses Pandas to process uploaded datasets.

Basic data cleaning includes:

- Removing rows containing missing values.
- Removing duplicate records.
- Generating descriptive statistical summaries.

## Database

SQLite is used to store user account information. The database is created locally when the application runs.

Uploaded CSV files and generated graphs are stored locally.

## Future Improvements

- Allow users to download cleaned datasets.
- Add more visualisation types.
- Add correlation analysis.
- Improve dataset management.
- Support larger datasets.
- Add more data analysis tools.

## Security Note

This project is a learning and portfolio application. Additional security improvements and deployment configuration are required before using it in a production environment.

## Author

**Mthokozisi Makhubu**

GitHub: https://github.com/mthokozisimakhubu
