from datetime import date, datetime, time

from user import *


class Admin(User):
    def run(self):
        while True:
            print("\nAdmin Dashboard")
            print("----------------")
            print("1. Manage Classes")
            print("2. Equipment Maintenance")
            print("3. Log Out")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.manage_classes()
            elif choice == "2":
                self.manage_equipment()
            elif choice == "3":
                break
            else:
                print("\nInvalid option. Please try again.")

            input("\nPress Enter to continue...")

    def create_new_class(self):
        print("\nCreate New Class")
        print("----------------")

        name = input("\nEnter class name: ").strip()

        if not name:
            print("\nClass name cannot be empty.")
            return

        try:
            class_date = date.fromisoformat(input("Enter class date (YYYY-MM-DD): "))

            start_time = time.fromisoformat(input("Enter class start time (HH:MM): "))

            end_time = time.fromisoformat(input("Enter class end time (HH:MM): "))

        except ValueError:
            print("\nInvalid date or time format.")
            return

        start_datetime = datetime.combine(class_date, start_time)
        end_datetime = datetime.combine(class_date, end_time)

        if start_datetime <= datetime.now():
            print("\nClass must be scheduled for a future date and time.")
            return

        if end_datetime <= start_datetime:
            print("\nEnd time must be later than start time.")
            return

        # Find trainers available for the selected time
        trainers = db.get_all_trainers()
        available_trainers = []

        for trainer in trainers:
            if db.is_trainer_available(
                trainer["user_id"],
                start_datetime,
                end_datetime,
            ):
                available_trainers.append(trainer)

        if not available_trainers:
            print("\nNo instructors are available for this time.")
            return

        print("\nAvailable Instructors")
        print("---------------------")

        for index, trainer in enumerate(available_trainers, start=1):
            print(
                f"{index}. {trainer['first_name']} "
                f"{trainer['last_name']}"
            )

        # Select instructor
        try:
            choice = int(input("\nSelect an instructor (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(available_trainers):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_trainer = available_trainers[choice - 1]

        # Find available rooms for the selected time
        available_rooms = db.get_available_rooms(
            start_datetime,
            end_datetime,
        )

        if not available_rooms:
            print("\nNo rooms are available for this time.")
            return

        print("\nAvailable Rooms")
        print("----------------")

        for index, room_id in enumerate(available_rooms, start=1):
            print(f"{index}. Room {room_id}")

        # Select room
        try:
            choice = int(input("\nSelect a room (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(available_rooms):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_room = available_rooms[choice - 1]

        # Enter class capacity
        try:
            capacity = int(input("\nEnter class capacity: "))

            if capacity <= 0:
                print("\nCapacity must be greater than zero.")
                return

        except ValueError:
            print("\nInvalid capacity.")
            return

        # Confirm new class details
        print("\nConfirm New Class")
        print("-----------------")
        print(f"Class Name: {name}")
        print(f"Date: {class_date.strftime('%b %d, %Y')}")
        print(f"Time: {start_time.strftime('%H:%M')} - {end_time.strftime('%H:%M')}")
        print(
            f"Instructor: {selected_trainer['first_name']} "
            f"{selected_trainer['last_name']}"
        )
        print(f"Room: {selected_room}")
        print(f"Capacity: {capacity}")

        confirmation = input("\nCreate this class? (y/n): ").strip().lower()

        if confirmation != "y":
            print("\nClass creation cancelled.")
            return

        # Insert new class into database
        result = db.insert_group_fitness_class(
            name,
            selected_trainer["user_id"],
            start_datetime,
            end_datetime,
            selected_room,
            capacity,
        )

        if result:
            print("\nClass created successfully.")
        else:
            print("\nFailed to create class.")

    def manage_classes(self):
        print("\nManage Classes")
        print("--------------")
        print("1. Create New Class")
        print("2. Modify Class")

        choice = input("\nSelect an option (0 to go back): ")

        if choice == "1":
            self.create_new_class()
        elif choice == "2":
            pass
        elif choice == "0":
            return
        else:
            print("\nInvalid option. Please try again.")

    def manage_equipment():
        pass
