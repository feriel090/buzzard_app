from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
import psycopg2
import os

app = Flask(__name__)
app.secret_key = "buzzard_secret_key"

# -----------------------------------------------------
# DATABASE CONNECTION (PostgreSQL via Render)
# -----------------------------------------------------
def get_db_connection():
    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    return conn

# -----------------------------------------------------
# HOME / DASHBOARD
# -----------------------------------------------------
@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_role = session.get('role')
    username = session.get('username')

    # Fetch expenses for the current user
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT category, amount, description FROM expenses WHERE user_id = %s", (session['user_id'],))
    expenses = cur.fetchall()
    conn.close()

    return render_template('index.html', username=username, role=user_role, expenses=expenses)

# -----------------------------------------------------
# LOGIN ROUTE
# -----------------------------------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, password, role FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['username'] = username
            session['role'] = user[2]
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'danger')

    return render_template('login.html')

# -----------------------------------------------------
# LOGOUT
# -----------------------------------------------------
@app.route('/logout')
def logout():
    session.clear()
    flash('You have logged out successfully.', 'info')
    return redirect(url_for('login'))

# -----------------------------------------------------
# CHANGE PASSWORD
# -----------------------------------------------------
@app.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        current = request.form['current']
        new = request.form['new']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE id = %s", (session['user_id'],))
        db_pass = cur.fetchone()[0]

        if check_password_hash(db_pass, current):
            hashed = generate_password_hash(new)
            cur.execute("UPDATE users SET password = %s WHERE id = %s", (hashed, session['user_id']))
            conn.commit()
            flash('Password changed successfully!', 'success')
        else:
            flash('Incorrect current password.', 'danger')

        conn.close()
        return redirect(url_for('change_password'))

    return render_template('change_password.html')

# -----------------------------------------------------
# ADMIN DASHBOARD
# -----------------------------------------------------
@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('index'))

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, username, role FROM users")
    users = cur.fetchall()
    conn.close()

    return render_template('admin_dashboard.html', users=users)

# -----------------------------------------------------
# ADD EMPLOYEE (Admin)
# -----------------------------------------------------
@app.route('/add_employee', methods=['POST'])
def add_employee():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('index'))

    username = request.form['username']
    password = generate_password_hash(request.form['password'])
    role = request.form['role']

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)", (username, password, role))
    conn.commit()
    conn.close()

    flash('New employee added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# -----------------------------------------------------
# EXPENSE SUBMISSION (Regular Employee)
# -----------------------------------------------------
@app.route('/add', methods=['POST'])
def add_expense():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    category = request.form['category']
    amount = request.form['amount']
    description = request.form['description']

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO expenses (user_id, category, amount, description) VALUES (%s, %s, %s, %s)",
                (session['user_id'], category, amount, description))
    conn.commit()
    conn.close()

    flash('Expense added successfully!', 'success')
    return redirect(url_for('index'))

# -----------------------------------------------------
# TABLE CREATION (For first-time setup)
# -----------------------------------------------------
@app.before_first_request
def create_tables():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(255) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'employee'
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id SERIAL PRIMARY KEY,
            user_id INT REFERENCES users(id),
            category VARCHAR(255),
            amount NUMERIC(10,2),
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# -----------------------------------------------------
# MAIN
# -----------------------------------------------------
if __name__ == '__main__':
    from waitress import serve
    port = int(os.environ.get("PORT", 5000))
    serve(app, host="0.0.0.0", port=port)
