from getpass import getpass
from database import connect_db
from security import hash_password

def main():
    print("Create a staff account (not available through the app)")
    role = input("Role (admin/driver): ").strip().lower()
    if role not in ("admin", "driver"):
        print("Invalid role. Choose admin or driver.")
        return
    name = input("Full name: ").strip()
    email = input("Email: ").strip().lower()
    password = getpass("Password: ")
    confirm = getpass("Confirm password: ")
    if not all((name, email, password)) or password != confirm:
        print("Please complete all fields and make sure passwords match.")
        return
    conn = connect_db()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (full_name,email,password_hash,role) VALUES (%s,%s,%s,%s)",
            (name, email, hash_password(password), role)
        )
        conn.commit()
        print(f"{role.title()} account created successfully.")
    except Exception as exc:
        conn.rollback()
        print(f"Could not create account: {exc}")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
