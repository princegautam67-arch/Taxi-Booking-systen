from database import connect_db
from security import hash_password

# Staff account details
staff_accounts = [
    {
        "name": "Hari Thapa",
        "email": "hari@gmail.com",
        "password": "hari123",
        "role": "driver"
    },
    {
        "name": "Shyam Sharma",
        "email": "shyam@gmail.com",
        "password": "shyam123",
        "role": "admin"
    }
]

def add_staff_accounts():
    connection = None
    cursor = None

    try:
        connection = connect_db()
        cursor = connection.cursor()

        for staff in staff_accounts:
            # Generate a secure hashed password
            password_hash = hash_password(staff["password"])

            # Check whether the email already exists
            cursor.execute(
                "SELECT user_id FROM users WHERE email = %s",
                (staff["email"],)
            )

            existing_user = cursor.fetchone()

            if existing_user:
                # Update the existing account
                cursor.execute("""
                    UPDATE users
                    SET full_name = %s,
                        password_hash = %s,
                        role = %s
                    WHERE email = %s
                """, (
                    staff["name"],
                    password_hash,
                    staff["role"],
                    staff["email"]
                ))

                print(staff["name"], "account updated successfully!")

            else:
                # Create a new account
                cursor.execute("""
                    INSERT INTO users
                    (full_name, email, password_hash, role)
                    VALUES (%s, %s, %s, %s)
                """, (
                    staff["name"],
                    staff["email"],
                    password_hash,
                    staff["role"]
                ))

                print(staff["name"], "account created successfully!")

        connection.commit()
        print("\nAll staff accounts are ready!")

    except Exception as e:
        if connection:
            connection.rollback()
        print("Error:", e)

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


add_staff_accounts()
