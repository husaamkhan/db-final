import mock_db

# =============================================================================
# DB HELPER FUNCTIONS
# =============================================================================


def get_user_by_username(username):
    for user in mock_db.users:
        if user["username"] == username:
            return user

    return None


def get_user_password(user_id):
    for user in mock_db.users:
        if user["user_id"] == user_id:
            return user["password"]

    return None


def get_user_role(user_id):
    for member in mock_db.members:
        if member["user_id"] == user_id:
            return "member"

    for trainer in mock_db.trainers:
        if trainer["user_id"] == user_id:
            return "trainer"

    for admin in mock_db.admins:
        if admin["user_id"] == user_id:
            return "admin"

    return None


# =============================================================================
# APPLICATION FUNCTIONS
# =============================================================================


def validate_credentials(username, password):
    user = get_user_by_username(username)

    if user is None:
        return None

    if user["password"] != password:
        return None

    return user


def login():
    while True:
        print("\nLogin")
        print("-----")

        username = input("Username: ")
        password = input("Password: ")

        user = validate_credentials(username, password)

        if user is None:
            print("\nInvalid username or password. Please try again.")
            continue

        role = get_user_role(user["user_id"])

        if role is None:
            print("\nUnable to determine user role.")
            continue

        print(f"\nWelcome, {username}!")
        print(f"Role: {role.capitalize()}")

        return {"user_id": user["user_id"], "username": username, "role": role}


def register():
    print("\nRegistration is not implemented yet.")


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
            break

        elif choice == "2":
            register()

        elif choice == "3":
            print("\nGoodbye!")
            break

        else:
            print("\nInvalid option. Please try again.")


if __name__ == "__main__":
    main()
