from database import connect_db
from security import verify_password

email = "hari@gmail.com"
password = "hari123"
selected_role = "driver"

conn = connect_db()
cursor = conn.cursor(dictionary=True)

cursor.execute(
    "SELECT * FROM users WHERE email = %s",
    (email,)
)

user = cursor.fetchone()

if not user:
    print("RESULT: Hari's email was not found.")
else:
    print("Name:", user["full_name"])
    print("Email:", user["email"])
    print("Database role:", user["role"])

    print(
        "Role matches:",
        user["role"] == selected_role
    )

    print(
        "Password matches:",
        verify_password(password, user["password_hash"])
    )

cursor.close()
conn.close()