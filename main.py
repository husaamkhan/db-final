import mock_db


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


def login(username, password):
    user = get_user_by_username(username)

    if user is None:
        return None

    if get_user_password(user["user_id"]) != password:
        return None

    role = get_user_role(user["user_id"])

    if role is None:
        return None

    return {"user_id": user["user_id"], "username": username, "role": role}


def main():
    print("Health and Fitness Club Management System")
    print("-----------------------------------------")

    username = input("Username: ")
    password = input("Password: ")

    user = login(username, password)

    if user:
        print(f"\nWelcome, {user['username']}!")
        print(f"Role: {user['role'].capitalize()}")
    else:
        print("\nInvalid username or password.")


if __name__ == "__main__":
    main()
