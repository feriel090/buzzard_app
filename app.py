from flask import Flask, render_template, request, redirect, session
from werkzeug.security import check_password_hash
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key'

# MySQL connection
db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "buzzard_expense_db")
)
cursor = db.cursor(dictionary=True)

# ----- Login Route -----
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user['password'], password):
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect('/dashboard')
        else:
            return "Invalid username or password"

    return render_template('login.html')

# ----- Dashboard (after login) -----
@app.route('/dashboard')
def dashboard():
    if 'username' in session:
        return f"Welcome {session['username']}! Role: {session['role']}"
    return redirect('/login')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)

