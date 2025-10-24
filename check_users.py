import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()

db = mysql.connector.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASSWORD", ""),
    database=os.getenv("DB_NAME", "buzzard_expense_db")
)
cursor = db.cursor()
cursor.execute("SELECT username, role FROM users")
for user in cursor.fetchall():
    print(user)
cursor.close()
db.close()
