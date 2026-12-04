from enum import Enum


class Role(Enum):
    MEMBER = "member"
    TRAINER = "trainer"
    ADMIN = "admin"


class User:
    def __init__(self, user_id, username):
        self.user_id = user_id
        self.username = username

    def run(self):
        pass


class Member(User):
    def run(self):
        while True:
            self.view_dashboard()
            break

    def view_dashboard(self):
        print("\nMember Dashboard")
        print("----------------")


class Trainer(User):
    def run(self):
        while True:
            self.view_schedule()
            break

    def view_schedule(self):
        print("\nTrainer Schedule")
        print("----------------")


class Admin(User):
    def run(self):
        print("\nAdmin Dashboard")
        print("----------------")
        print("1. Manage Members")
        print("2. Manage Trainers")
        print("3. Manage Classes")
        print("4. Manage Room Bookings")
        print("5. Equipment Maintenance")
        print("6. Billing and Payments")
