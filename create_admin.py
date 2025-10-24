import mysql.connector
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv
import os

# Load environment variables from .env
load_dotenv()

# Admin credentials
USERNAME = "admin"
PASSWORD = "Hotdog2025"  # change this if you want
ROLE = "admin"

# Hash the password
hashed_password = generate_password_hash(PASSWORD)

# Connect to MySQL
try:
    db = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "buzzard_expense_db")
    )
    cursor = db.cursor()
    print("✅ Connected to MySQL successfully!")
except mysql.connector.Error as err:
    print("❌ MySQL connection error:", err)
    exit(1)

# Insert admin user
try:
    cursor.execute(
        "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
        (USERNAME, hashed_password, ROLE)
    )
    db.commit()
    print(f"✅ Admin user '{USERNAME}' created successfully!")
except mysql.connector.IntegrityError:
    print(f"⚠️ Admin user '{USERNAME}' already exists.")
finally:
    cursor.close()
    db.close()
