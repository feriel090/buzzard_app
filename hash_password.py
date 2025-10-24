from werkzeug.security import generate_password_hash

# Replace with your desired password
password = "Hotdog2025"

# Generate the hashed password
hashed = generate_password_hash(password)

# Print it so you can copy and use it in MySQL
print(hashed)
