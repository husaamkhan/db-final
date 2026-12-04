import mock_db
from user import *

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
            return Role.MEMBER

    for trainer in mock_db.trainers:
        if trainer["user_id"] == user_id:
            return Role.TRAINER

    for admin in mock_db.admins:
        if admin["user_id"] == user_id:
            return Role.ADMIN

    return None


def insert_member(username, password, first_name, last_name):
    if get_user_by_username(username) is not None:
        print("\nUsername is already taken.")
        return False

    user_id = mock_db.next_id

    mock_db.users.append(
        {"user_id": user_id, "username": username, "password": password}
    )

    mock_db.members.append(
        {"user_id": user_id, "first_name": first_name, "last_name": last_name}
    )

    mock_db.next_id += 1
    return True


# =============================================================================
# APPLICATION FUNCTIONS
# =============================================================================


# Validate credentials from db
def validate_credentials(username, password):
    user = get_user_by_username(username)

    if user is None:
        return None

    if user["password"] != password:
        return None

    return user


# Get and validate user credentials and returns User instance
def login():
    while True:
        print("\nLogin")
        print("-----")

        username = input("Username: ")
        password = input("Password: ")

        user_data = validate_credentials(username, password)

        if user_data is None:
            print("\nInvalid username or password. Please try again.")
            continue

        role = get_user_role(user_data["user_id"])

        if role is None:
            print("\nUnable to determine user role.")
            continue

        print(f"\nWelcome, {username}!")
        print(f"Role: {role.value.capitalize()}")

        if role == Role.MEMBER:
            return Member(user_data["user_id"], user_data["username"])

        elif role == Role.TRAINER:
            return Trainer(user_data["user_id"], user_data["username"])

        else:
            return Admin(user_data["user_id"], user_data["username"])


# Get basic profile info and register new member in db
def register():
    print("\nMember Registration")
    print("-------------------")

    username = input("Username: ").strip()
    password = input("Password: ").strip()
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()

    if not username or not password or not first_name or not last_name:
        print("\nAll fields are required.")
        return

    # Insert member in db
    if insert_member(username, password, first_name, last_name):
        print("\nRegistration successful!")
    else:
        print("\nRegistration failed.")


def main():
    user = None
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
            return

        else:
            print("\nInvalid option. Please try again.")

    user.run()


if __name__ == "__main__":
    main()
