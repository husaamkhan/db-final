from user import *


class Trainer(User):
    def run(self):
        while True:
            self.view_dashboard()
            print("\nTrainer Menu")
            print("1. Modify Availability")
            print("2. Lookup Member")
            print("3. Log Out")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.modify_availability()
            elif choice == "2":
                pass
            elif choice == "3":
                break
            else:
                print("\nInvalid option. Please try again.")

    def view_dashboard(self):
        self.view_availability()

        print("\nYour Upcoming Sessions")
        print("----------------------")

        upcoming_sessions = db.get_upcoming_trainer_sessions(self.user_id)
        if not upcoming_sessions:
            print("No sessions")

        else:
            self.print_trainer_sessions(upcoming_sessions)

    def view_availability(self):
        print("\nYour Availability")
        print("-----------------")

        availabilities = db.get_specific_trainer_availability(self.user_id)

        self.print_availability_entries(
            availabilities,
            show_instructor_name=False,
        )

    # Prints upcoming sessions for the trainer
    def print_trainer_sessions(self, sessions):
        if not sessions:
            print("No sessions.")
            return

        for session in sessions:
            start_datetime = session["start_time"]
            end_datetime = session["end_time"]

            date = start_datetime.strftime("%Y-%m-%d")
            time = f"{start_datetime.strftime('%H:%M')} - {end_datetime.strftime('%H:%M')}"

            session_type = session["session_type"].upper()
            members = db.get_class_members(session["class_id"])

            print(
                f"\n[{date}] {time} - {session_type} "
                f"({len(members)}/{session['capacity']})"
            )
            print("\nAttendees:")

            if members:
                for member in members:
                    print(f"\n- {member['first_name']} {member['last_name']}")
            else:
                print("\n- None")

    def modify_availability(self):
        while True:
            print("\nModify Availability")
            print("-------------------")
            print("1. Add New Availability")
            print("2. Update Availability")
            print("3. Delete Availability")
            print("0. Go Back")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.add_availability()
            elif choice == "2":
                self.update_availability()
            elif choice == "3":
                self.delete_availability()
            elif choice == "0":
                return
            else:
                print("\nInvalid option. Please try again.")

    # Gets user input for time slot, constructs and returns availability data to
    # be added to db
    def select_availability(self):
        print("\nSelect Availability Type")
        print("------------------------")
        print("1. Specific Date Availability")
        print("2. Recurring Availability")
        print("0. Go Back")

        choice = input("\nSelect an option: ")

        if choice == "0":
            return None

        elif choice == "1":
            is_recurring = False
            specific_date = input("\nEnter date (YYYY-MM-DD): ")
            day_of_week = None

        elif choice == "2":
            is_recurring = True
            specific_date = None

            days = [
                "Sunday",
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
                "Friday",
                "Saturday",
            ]

            print("\nDays of the Week")
            for index, day in enumerate(days):
                print(f"{index}. {day}")

            day_choice = input("\nSelect a day: ")

            if not day_choice.isdigit() or not 0 <= int(day_choice) < 7:
                print("\nInvalid day selection.")
                return None

            day_of_week = int(day_choice)

        else:
            print("\nInvalid option. Please try again.")
            return None

        start_time = input("\nEnter start time (HH:MM): ")
        end_time = input("Enter end time (HH:MM): ")

        return (
            is_recurring,
            day_of_week,
            specific_date,
            start_time,
            end_time,
        )

    # Adds new time slot to trainer availability
    def add_availability(self):
        availability_data = self.select_availability()

        if not availability_data:
            return

        result = db.insert_trainer_availability(
            self.user_id,
            *availability_data,
        )

        if result:
            print("\nAvailability added successfully.")
        else:
            print("\nUnable to add availability.")

    def update_availability(self):
        availabilities = db.get_specific_trainer_availability(self.user_id)

        if not availabilities:
            print("\nNo availability entries to update.")
            return

        # Display current availabilities
        availabilities = self.print_availability_entries(
            availabilities,
            numbered=True,
        )

        # User picks availability to change
        try:
            choice = int(input("\nSelect availability to update (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(availabilities):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_availability = availabilities[choice - 1]

        # User enters new availability data
        availability_data = self.select_availability()

        if not availability_data:
            return

        # Update availability in db
        result = db.update_trainer_availability(
            selected_availability["availability_id"],
            *availability_data,
        )

        if result:
            print("\nAvailability updated successfully.")
        else:
            print("\nUnable to update availability.")
