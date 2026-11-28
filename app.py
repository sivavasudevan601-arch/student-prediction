from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3, os
import numpy as np
from sklearn.ensemble import RandomForestRegressor

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key")
DB = os.path.join(os.path.dirname(__file__), "students.db")

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            attendance REAL NOT NULL, exam REAL NOT NULL,
            assignment REAL NOT NULL, project REAL NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id))""")

# Demo ML model. Replace synthetic training data with real, consented historical
# student records before using this for real academic decisions.
def train_model():
    rng = np.random.default_rng(42)
    X = rng.uniform(0, 100, (1200, 4))
    noise = rng.normal(0, 5, 1200)
    y = np.clip(0.20*X[:,0] + 0.45*X[:,1] + 0.15*X[:,2] + 0.20*X[:,3] + noise, 0, 100)
    model = RandomForestRegressor(n_estimators=120, random_state=42)
    model.fit(X, y)
    return model

model = train_model()

def logged_in_user():
    if "user_id" not in session:
        return None
    with get_db() as db:
        return db.execute("SELECT id, name, email FROM users WHERE id=?",
                          (session["user_id"],)).fetchone()

@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.")
            return render_template("register.html")
        try:
            with get_db() as db:
                cur = db.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                    (name, email, generate_password_hash(password)))
                session["user_id"] = cur.lastrowid
            return redirect(url_for("dashboard"))
        except sqlite3.IntegrityError:
            flash("That email is already registered.")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Incorrect email or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    user = logged_in_user()
    if not user:
        return redirect(url_for("login"))

    if request.method == "POST":
        try:
            values = [float(request.form[k]) for k in ("attendance", "exam", "assignment", "project")]
            if any(v < 0 or v > 100 for v in values):
                raise ValueError()
            with get_db() as db:
                db.execute("""INSERT INTO performance
                    (user_id,attendance,exam,assignment,project) VALUES(?,?,?,?,?)""",
                    (user["id"], *values))
            flash("Your performance data has been saved.")
            return redirect(url_for("dashboard"))
        except (ValueError, KeyError):
            flash("Please enter valid scores from 0 to 100.")

    with get_db() as db:
        record = db.execute("""SELECT * FROM performance WHERE user_id=?
            ORDER BY id DESC LIMIT 1""", (user["id"],)).fetchone()

    if record:
        values = [record["attendance"], record["exam"], record["assignment"], record["project"]]
        prediction = float(model.predict([values])[0])
        prediction = round(max(0, min(100, prediction)), 1)
        if prediction >= 75:
            level, message = "Excellent", "Keep up the consistent work."
        elif prediction >= 60:
            level, message = "Good", "You are progressing well. Focus on weaker areas."
        elif prediction >= 40:
            level, message = "Needs improvement", "Build a regular study routine and submit work on time."
        else:
            level, message = "At risk", "Speak with your faculty or mentor and make an improvement plan."
        chart_values = [round(v, 1) for v in values]
    else:
        prediction, level, message = None, None, None
        chart_values = [0, 0, 0, 0]

    return render_template("dashboard.html", user=user, record=record,
        prediction=prediction, level=level, message=message, chart_values=chart_values)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
