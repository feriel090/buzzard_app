from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "supersecretkey")  # Set a secret key for session

# ---------- MySQL Connection ----------
try:
    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "buzzard_expense_db")
    )
    cursor = db.cursor(dictionary=True)
    print("✅ Connected to MySQL successfully!")
except mysql.connector.Error as err:
    print("❌ MySQL connection error:", err)
    exit(1)

# ---------- Create Users Table ----------
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(255) UNIQUE,
    password VARCHAR(255),
    role ENUM('user','finance','hr','admin') DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")
db.commit()

# ---------- Routes ----------
@app.route("/")
def home():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        if user and check_password_hash(user["password"], password):
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect("/dashboard")
        else:
            flash("Invalid username or password")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "username" not in session:
        return redirect("/login")
    role = session.get("role")
    return render_template("dashboard.html", username=session.get("username"), role=role)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

@app.route("/change_password", methods=["GET", "POST"])
def change_password():
    if "username" not in session:
        return redirect("/login")
    if request.method == "POST":
        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        cursor.execute("SELECT * FROM users WHERE username=%s", (session["username"],))
        user = cursor.fetchone()
        if user and check_password_hash(user["password"], old_password):
            hashed = generate_password_hash(new_password)
            cursor.execute("UPDATE users SET password=%s WHERE username=%s", (hashed, session["username"]))
            db.commit()
            flash("Password updated successfully!")
            return redirect("/dashboard")
        else:
            flash("Old password is incorrect!")
    return render_template("change_password.html")

@app.route("/admin_dashboard", methods=["GET", "POST"])
def admin_dashboard():
    if session.get("role") != "admin":
        flash("Access denied!")
        return redirect("/dashboard")
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        role = request.form["role"]
        admin_secret = request.form["admin_secret"]
        if admin_secret != os.getenv("ADMIN_SECRET", "adminsecret"):
            flash("Invalid admin secret!")
        else:
            hashed = generate_password_hash(password)
            try:
                cursor.execute("INSERT INTO users (username, password, role) VALUES (%s,%s,%s)",
                               (username, hashed, role))
                db.commit()
                flash(f"User {username} created successfully!")
            except mysql.connector.IntegrityError:
                flash("Username already exists!")
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    return render_template("admin_dashboard.html", users=users)

@app.route("/finance")
def finance():
    if session.get("role") not in ["finance", "admin"]:
        flash("Access denied!")
        return redirect("/dashboard")
    return render_template("finance.html")

@app.route("/hr")
def hr():
    if session.get("role") not in ["hr", "admin"]:
        flash("Access denied!")
        return redirect("/dashboard")
    return render_template("hr.html")

# ---------- Run App ----------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=8000)
