from flask import Flask, render_template, request, redirect
import pickle
import numpy as np
import sqlite3
from datetime import datetime

app = Flask(__name__)

# Load trained model
model = pickle.load(open("model.pkl", "rb"))

# Initialize database
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nitrogen REAL,
            phosphorus REAL,
            potassium REAL,
            temperature REAL,
            humidity REAL,
            ph REAL,
            rainfall REAL,
            recommended_crop TEXT,
            confidence REAL,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/predict", methods=["POST"])
def predict():
    try:
        features = [
            float(request.form["N"]),
            float(request.form["P"]),
            float(request.form["K"]),
            float(request.form["temperature"]),
            float(request.form["humidity"]),
            float(request.form["ph"]),
            float(request.form["rainfall"])
        ]

        prediction = model.predict([features])[0]
        probabilities = model.predict_proba([features])[0]
        confidence = round(max(probabilities) * 100, 2)

        # Save to database
        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO recommendations (
                nitrogen, phosphorus, potassium,
                temperature, humidity, ph, rainfall,
                recommended_crop, confidence, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (*features, prediction, confidence, datetime.now()))

        conn.commit()
        conn.close()

        return render_template(
            "result.html",
            crop=prediction,
            confidence=confidence
        )

    except Exception as e:
        return str(e)

@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM recommendations ORDER BY created_at DESC")
    data = cursor.fetchall()

    conn.close()

    return render_template("dashboard.html", records=data)

if __name__ == "__main__":
    app.run(debug=True)
