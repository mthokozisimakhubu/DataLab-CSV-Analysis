
from flask import Flask, request, render_template, redirect, url_for, session, flash
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import os
import uuid

from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)

# Secret key for user sessions
app.secret_key = "change-this-to-a-private-secret-key"

#------------------------------------------------------#
#                  FILE LOCATIONS                      #
#------------------------------------------------------#

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, "nightimes.db")

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

STATIC_FOLDER = os.path.join(BASE_DIR, "static")

# Create folders if they do not exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(STATIC_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Maximum upload size: 16 MB
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024


#------------------------------------------------------#
#                  DATABASE SETUP                      #
#------------------------------------------------------#

def init_db():

    db = sqlite3.connect(DB_PATH)

    db.execute("""
        CREATE TABLE IF NOT EXISTS heron (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            password TEXT,
            age INTEGER
        )
    """)

    db.commit()
    db.close()


# Initialize database
init_db()


#------------------------------------------------------#
#                LOAD USER DATASET                     #
#------------------------------------------------------#

def load_dataset():

    # Get the uploaded dataset belonging to the current session
    filename = session.get("dataset")

    if not filename:
        return None

    csv_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.exists(csv_path):
        return None

    # Load CSV using Pandas
    df = pd.read_csv(csv_path)

    return df


#------------------------------------------------------#
#                     HOME PAGE                        #
#------------------------------------------------------#

@app.route("/")
def home():

    if session.get("user"):
        return redirect(url_for("dashboard"))

    return redirect(url_for("login"))


#------------------------------------------------------#
#                       SIGNUP                         #
#------------------------------------------------------#

@app.route("/signup", methods=["GET", "POST"])
def signup():

    if request.method == "POST":

        name = request.form.get("name")
        age = request.form.get("age")
        password = request.form.get("password")

        if not name or not age or not password:
            flash("Please complete all fields.")
            return redirect(url_for("signup"))

        # Protect password before saving it
        hashed_password = generate_password_hash(password)

        db = sqlite3.connect(DB_PATH)

        # Check whether username already exists
        existing_user = db.execute(
            "SELECT * FROM heron WHERE name = ?", (name,)
        ).fetchone()

        if existing_user:
            db.close()
            flash("Username already exists.")
            return redirect(url_for("signup"))

        # Insert new user
        db.execute(
            "INSERT INTO heron (name, password, age) VALUES (?, ?, ?)",
            (name, hashed_password, age)
        )

        db.commit()
        db.close()

        flash("Account created successfully. Please login.")

        return redirect(url_for("login"))

    return render_template("signup.html")


#------------------------------------------------------#
#                        LOGIN                         #
#------------------------------------------------------#

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        name = request.form.get("name")
        password = request.form.get("password")

        db = sqlite3.connect(DB_PATH)

        # Find user by username
        user = db.execute(
            "SELECT * FROM heron WHERE name = ?", (name,)
        ).fetchone()

        db.close()

        # Check username and password
        if user and check_password_hash(user[2], password):

            session["user"] = user[1]

            return redirect(url_for("dashboard"))

        else:
            flash("Invalid username or password.")

    return render_template("login.html")


#------------------------------------------------------#
#                       LOGOUT                         #
#------------------------------------------------------#

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


#------------------------------------------------------#
#                     DASHBOARD                        #
#------------------------------------------------------#

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    # Only logged-in users can access dashboard
    if not session.get("user"):
        return redirect(url_for("login"))

    if request.method == "POST":

        # Get uploaded file
        file = request.files.get("file")

        if not file or file.filename == "":
            flash("Please select a CSV file.")
            return redirect(url_for("dashboard"))

        # Check file extension
        if not file.filename.lower().endswith(".csv"):
            flash("Only CSV files are allowed.")
            return redirect(url_for("dashboard"))

        # Create a unique filename
        filename = uuid.uuid4().hex + "_" + secure_filename(file.filename)

        csv_path = os.path.join(UPLOAD_FOLDER, filename)

        # Save uploaded file
        file.save(csv_path)

        try:

            # Test whether Pandas can read the CSV
            df = pd.read_csv(csv_path)

            if df.empty or len(df.columns) == 0:
                raise ValueError("The CSV file is empty.")

            # Save filename in current user session
            session["dataset"] = filename

            flash("Dataset uploaded successfully!")

        except Exception:
            
            # Delete invalid upload
            if os.path.exists(csv_path):
                os.remove(csv_path)

            flash("Unable to read this CSV file. Please check your file.")

        return redirect(url_for("dashboard"))

    # Load current user's dataset
    df = load_dataset()

    if df is not None:

        rows = len(df)
        columns = len(df.columns)
        missing = int(df.isnull().sum().sum())
        filename = session.get("dataset")

    else:

        rows = 0
        columns = 0
        missing = 0
        filename = None

    return render_template(
        "dashboard.html",
        filename=filename,
        rows=rows,
        columns=columns,
        missing=missing
    )


#------------------------------------------------------#
#                    DATASET TABLE                     #
#------------------------------------------------------#

@app.route("/data")
def dataa():

    if not session.get("user"):
        return redirect(url_for("login"))

    df = load_dataset()

    if df is None:
        flash("Please upload a dataset first.")
        return redirect(url_for("dashboard"))

    # Remove missing values
    df = df.dropna()

    # Remove duplicate records
    df = df.drop_duplicates()

    # Convert dataset into HTML table
    table = df.to_html(
        index=False,
        classes="table table-striped table-hover",
        border=0
    )

    # Generate statistical summary
    summary = df.describe(include="all").fillna("")

    summary = summary.to_html(
        classes="table table-bordered",
        border=0
    )

    return render_template(
        "data.html",
        table=table,
        summary=summary
    )


#------------------------------------------------------#
#                  DATA VISUALIZATION                  #
#------------------------------------------------------#

@app.route("/visualization", methods=["GET", "POST"])
def visualization():

    if not session.get("user"):
        return redirect(url_for("login"))

    df = load_dataset()

    if df is None:
        flash("Please upload a dataset first.")
        return redirect(url_for("dashboard"))

    # Get column names from dataset
    columns = df.columns.tolist()

    graph = False

    if request.method == "POST":

        # Get selected columns and graph type
        x_column = request.form.get("x_column")
        y_column = request.form.get("y_column")
        graph_type = request.form.get("graph_type")

        # Check selected columns
        if x_column not in columns or y_column not in columns:
            flash("Please select valid columns.")
            return redirect(url_for("visualization"))

        # Prepare data for plotting
        plot_data = df[[x_column, y_column]].copy()

        # Y-axis must contain numerical values
        plot_data[y_column] = pd.to_numeric(
            plot_data[y_column], errors="coerce"
        )

        plot_data = plot_data.dropna()

        if plot_data.empty:
            flash("No valid numerical data available for this graph.")
            return redirect(url_for("visualization"))

        # Create graph
        plt.figure(figsize=(10, 5))

        if graph_type == "line":

            plt.plot(
                plot_data[x_column],
                plot_data[y_column],
                marker="o"
            )

        elif graph_type == "scatter":

            # Scatter plots require numerical X and Y values
            plot_data[x_column] = pd.to_numeric(
                plot_data[x_column], errors="coerce"
            )

            plot_data = plot_data.dropna()

            if plot_data.empty:
                plt.close()
                flash("Scatter plots require numerical X and Y columns.")
                return redirect(url_for("visualization"))

            plt.scatter(
                plot_data[x_column],
                plot_data[y_column]
            )

        elif graph_type == "bar":

            plt.bar(
                plot_data[x_column].astype(str),
                plot_data[y_column]
            )

        else:

            plt.close()
            flash("Invalid graph type.")
            return redirect(url_for("visualization"))

        # Add graph labels
        plt.title(f"{y_column} vs {x_column}")
        plt.xlabel(x_column)
        plt.ylabel(y_column)

        plt.xticks(rotation=45)
        plt.tight_layout()

        # Save graph
        graph_path = os.path.join(STATIC_FOLDER, "graph.png")

        plt.savefig(graph_path)

        # Close graph
        plt.close()

        graph = True

    return render_template(
        "visualization.html",
        columns=columns,
        graph=graph
    )


#------------------------------------------------------#
#                   RUN APPLICATION                    #
#------------------------------------------------------#

if __name__ == "__main__":

    app.run(debug=True)
