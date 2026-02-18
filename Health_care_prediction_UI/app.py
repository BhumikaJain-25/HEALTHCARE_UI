from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

# OPTIONAL: If you used scaling in notebook
# scaler = pickle.load(open("scaler.pkl", "rb"))


app = Flask(__name__)
app.secret_key = "health_ai_secret"

# ---------------- DATABASE CONNECTION ----------------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- CREATE DATABASE TABLES ----------------
def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    # HEART TABLE (11 FEATURES)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS heart_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        age REAL,
        sex INTEGER,
        cp INTEGER,
        trestbps REAL,
        chol REAL,
        thalach REAL,
        exang INTEGER,
        oldpeak REAL,
        slope INTEGER,
        ca INTEGER,
        thal INTEGER,
        result TEXT,
        date TEXT
    )
    """)

    # DIABETES TABLE (8 FEATURES)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS diabetes_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        pregnancies REAL,
        glucose REAL,
        blood_pressure REAL,
        skin_thickness REAL,
        insulin REAL,
        bmi REAL,
        dpf REAL,
        age REAL,
        result TEXT,
        date TEXT
    )
    """)

    # PARKINSON TABLE (22+ FEATURES)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS parkinson_predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        fo REAL,
        fhi REAL,
        flo REAL,
        jitter_percent REAL,
        jitter_abs REAL,
        rap REAL,
        ppq REAL,
        ddp REAL,
        shimmer REAL,
        shimmer_db REAL,
        apq3 REAL,
        apq5 REAL,
        apq REAL,
        dda REAL,
        nhr REAL,
        hnr REAL,
        rpde REAL,
        dfa REAL,
        spread1 REAL,
        spread2 REAL,
        d2 REAL,
        ppe REAL,
        result TEXT,
        date TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- AUTH ROUTES ----------------
@app.route("/")
def login():
    return render_template("login.html")

@app.route("/signup")
def signup():
    return render_template("signup.html")

@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )
        conn.commit()
        return redirect(url_for("login"))
    except:
        return "Email already exists!"
    finally:
        conn.close()

@app.route("/login_auth", methods=["POST"])
def login_auth():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    user = cursor.fetchone()
    conn.close()

    if user:
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(url_for("dashboard"))
    else:
        return "Invalid Email or Password"

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", user=session["username"])

# ---------------- HEART ----------------
@app.route("/heart")
def heart():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("heart.html")

@app.route("/predict_heart", methods=["POST"])
def predict_heart():
    if "user_id" not in session:
        return redirect(url_for("login"))

    data = (
        request.form["age"],
        request.form["sex"],
        request.form["cp"],
        request.form["trestbps"],
        request.form["chol"],
        request.form["thalach"],
        request.form["exang"],
        request.form["oldpeak"],
        request.form["slope"],
        request.form["ca"],
        request.form["thal"]
    )

    # Dummy Logic (Replace with model.pkl later)
    result = "High Risk" if float(data[4]) > 240 else "Low Risk"

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO heart_predictions 
        (user_id, age, sex, cp, trestbps, chol, thalach, exang, oldpeak, slope, ca, thal, result, date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (session["user_id"], *data, result, datetime.now()))

    conn.commit()
    conn.close()
    return render_template("result.html", result=result)

# ---------------- DIABETES ----------------
@app.route("/diabetes")
def diabetes():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("diabetes.html")

@app.route("/predict_diabetes", methods=["POST"])
def predict_diabetes():
    if "user_id" not in session:
        return redirect(url_for("login"))

    data = (
        request.form["pregnancies"],
        request.form["glucose"],
        request.form["blood_pressure"],
        request.form["skin_thickness"],
        request.form["insulin"],
        request.form["bmi"],
        request.form["dpf"],
        request.form["age"]
    )

    result = "Diabetic" if float(data[1]) > 140 else "Non-Diabetic"

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO diabetes_predictions
        (user_id, pregnancies, glucose, blood_pressure, skin_thickness,
         insulin, bmi, dpf, age, result, date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (session["user_id"], *data, result, datetime.now()))

    conn.commit()
    conn.close()
    return render_template("result.html", result=result)

# ---------------- PARKINSON ----------------
@app.route("/parkinson")
def parkinson():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("parkinson.html")

@app.route("/predict_parkinson", methods=["POST"])
def predict_parkinson():
    if "user_id" not in session:
        return redirect(url_for("login"))

    features = [
        request.form["fo"], request.form["fhi"], request.form["flo"],
        request.form["jitter_percent"], request.form["jitter_abs"],
        request.form["rap"], request.form["ppq"], request.form["ddp"],
        request.form["shimmer"], request.form["shimmer_db"],
        request.form["apq3"], request.form["apq5"], request.form["apq"],
        request.form["dda"], request.form["nhr"], request.form["hnr"],
        request.form["rpde"], request.form["dfa"], request.form["spread1"],
        request.form["spread2"], request.form["d2"], request.form["ppe"]
    ]

    # Dummy Logic (replace with ML model later)
    result = "Parkinson Detected" if float(features[0]) < 120 else "Healthy"

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO parkinson_predictions
        (user_id, fo, fhi, flo, jitter_percent, jitter_abs, rap, ppq, ddp,
         shimmer, shimmer_db, apq3, apq5, apq, dda, nhr, hnr,
         rpde, dfa, spread1, spread2, d2, ppe, result, date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (session["user_id"], *features, result, datetime.now()))

    conn.commit()
    conn.close()
    return render_template("result.html", result=result)

# ---------------- HISTORY ----------------
@app.route("/history")
def history():
    if "user_id" not in session:
        return redirect(url_for("login"))

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM heart_predictions WHERE user_id=?", (session["user_id"],))
    heart = cursor.fetchall()

    cursor.execute("SELECT * FROM diabetes_predictions WHERE user_id=?", (session["user_id"],))
    diabetes = cursor.fetchall()

    cursor.execute("SELECT * FROM parkinson_predictions WHERE user_id=?", (session["user_id"],))
    parkinson = cursor.fetchall()

    conn.close()

    return render_template("history.html",
                           heart=heart,
                           diabetes=diabetes,
                           parkinson=parkinson)

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
