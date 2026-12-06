from user import *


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
