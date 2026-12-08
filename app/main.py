import re
from datetime import datetime

import db_helpers as db
from admin import Admin
from member import Member
from trainer import Trainer
from user_roles import Role


# Get and validate user credentials and returns User instance
def login():
    while True:
        print("\nLogin")
        print("-----")

        username = input("Username: ")
        password = input("Password: ")

        user_data = db.validate_credentials(username, password)

        if user_data is None:
            print("\nInvalid username or password. Please try again.")
            continue

        # Determine user role and extract user specific data (e.g date of birth)
        role = Role.MEMBER
        role_specific_data = db.get_member(user_data["user_id"])

        if not role_specific_data:
            role = Role.TRAINER
            role_specific_data = db.get_trainer(user_data["user_id"])

            if not role_specific_data:
                role = Role.ADMIN
                role_specific_data = db.get_admin(user_data["user_id"])

                if not role_specific_data:
                    print("Could not determine user role!")
                    return None

        print(f"\nWelcome, {username}!")
        print(f"Role: {role.value.capitalize()}")

        if role == Role.MEMBER:
            return Member(
                user_data["user_id"],
                user_data["username"],
                user_data["email"],
                user_data["first_name"],
                user_data["last_name"],
                role_specific_data["date_of_birth"],
            )

        elif role == Role.TRAINER:
            return Trainer(
                user_data["user_id"],
                user_data["username"],
                user_data["email"],
                user_data["first_name"],
                user_data["last_name"],
            )

        else:
            return Admin(
                user_data["user_id"],
                user_data["username"],
                user_data["email"],
                user_data["first_name"],
                user_data["last_name"],
            )


# Checks if email is valid based on regex pattern
def validate_email(email):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email) is not None


# Checks if date of birth is valid
def validate_dob(dob):
    try:
        dob = datetime.strptime(dob, "%Y-%m-%d").date()
        return dob <= datetime.today().date()
    except ValueError:
        return False


# Get basic profile info and register new member in db
def register():
    print("\nMember Registration")
    print("-------------------")

    email = input("E-Mail: ").strip()
    if not validate_email(email):
        print("Invalid email address!")
        print("Registration failed.")
        return

    username = input("Username: ").strip()
    password = input("Password: ").strip()
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    dob = input("Date of birth (YYYY-MM-DD): ").strip()

    if not validate_dob(dob):
        print("Invalid date of birth!")
        print("Registration failed")
        return

    if (
        not email
        or not username
        or not password
        or not first_name
        or not last_name
        or not dob
    ):
        print("\nAll fields are required.")
        return

    if db.insert_member(username, password, first_name, last_name, email, dob):
        print("\nRegistration successful!")
    else:
        print("\nRegistration failed.")


def main():
    while True:
        print("\nHealth and Fitness Club Management System")
        print("-----------------------------------------")
        print("1. Login")
        print("2. Register")
        print("3. Exit")

        choice = input("\nSelect an option: ")

        if choice == "1":
            user = login()

            if user is None:
                continue

        elif choice == "2":
            register()
            continue

        elif choice == "3":
            print("\nGoodbye!")
            return

        else:
            print("\nInvalid option. Please try again.")
            continue

        user.run()


if __name__ == "__main__":
    main()
