from datetime import date, time

from member import *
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
                self.lookup_member()
            elif choice == "3":
                break
            else:
                print("\nInvalid option. Please try again.")

            input("\nPress Enter to continue...")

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

            session_date = start_datetime.strftime("%Y-%m-%d")
            session_time = (
                f"{start_datetime.strftime('%H:%M')} - {end_datetime.strftime('%H:%M')}"
            )

            session_type = session["session_type"].upper()
            members = db.get_class_members(session["session_id"])

            print(
                f"\n[{session_date}] {session_time} - {session_type} "
                f"({len(members)}/{session['capacity']})"
            )
            print("\nAttendees:")

            if members:
                for member in members:
                    print(f"\n- {member['first_name']} {member['last_name']}")
            else:
                print("\n- None")

    # Checks whether a proposed availability overlaps with an existing entry
    def has_availability_conflict(
        self,
        is_recurring,
        day_of_week,
        specific_date,
        start_time,
        end_time,
        availability_id=None,
    ):
        if isinstance(specific_date, str):
            specific_date = date.fromisoformat(specific_date)

        if isinstance(start_time, str):
            start_time = time.fromisoformat(start_time)

        if isinstance(end_time, str):
            end_time = time.fromisoformat(end_time)

        availabilities = db.get_specific_trainer_availability(self.user_id)

        for availability in availabilities:
            # Skip the availability currently being updated
            if availability["availability_id"] == availability_id:
                continue

            existing_recurring = availability["is_recurring"]
            existing_date = availability["specific_date"]
            existing_day = availability["day_of_week"]

            # Check whether the two availabilities apply to the same day
            if is_recurring and existing_recurring:
                same_day = day_of_week == existing_day

            elif not is_recurring and not existing_recurring:
                same_day = specific_date == existing_date

            elif is_recurring:
                specific_day = (existing_date.weekday() + 1) % 7
                same_day = day_of_week == specific_day

            else:
                proposed_day = (specific_date.weekday() + 1) % 7
                same_day = proposed_day == existing_day

            if not same_day:
                continue

            existing_start = availability["start_time"]
            existing_end = availability["end_time"]

            # Check whether the time ranges overlap
            if start_time < existing_end and end_time > existing_start:
                return True

        return False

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

        if self.has_availability_conflict(*availability_data):
            print("\nThis availability overlaps with an existing entry.")
            return

        result = db.insert_trainer_availability(
            self.user_id,
            *availability_data,
        )

        if result:
            print("\nAvailability added successfully.")
        else:
            print("\nUnable to add availability.")

    # Checks whether updating an availability would affect scheduled sessions
    def has_scheduled_session_conflict(self, availability_id, availability_data):
        availabilities = db.get_specific_trainer_availability(self.user_id)
        sessions = db.get_upcoming_trainer_sessions(self.user_id)

        selected_availability = None

        for availability in availabilities:
            if availability["availability_id"] == availability_id:
                selected_availability = availability
                break

        if selected_availability is None:
            return False

        if availability_data is not None:
            (
                is_recurring,
                day_of_week,
                specific_date,
                start_time,
                end_time,
            ) = availability_data

            if isinstance(specific_date, str):
                specific_date = date.fromisoformat(specific_date)

            if isinstance(start_time, str):
                start_time = time.fromisoformat(start_time)

            if isinstance(end_time, str):
                end_time = time.fromisoformat(end_time)
        else:
            is_recurring = selected_availability["is_recurring"]
            day_of_week = selected_availability["day_of_week"]
            specific_date = selected_availability["specific_date"]

        for session in sessions:
            session_start = session["start_time"]
            session_end = session["end_time"]

            session_date = session_start.date()
            session_day = (session_date.weekday() + 1) % 7

            if selected_availability["is_recurring"]:
                if selected_availability["day_of_week"] != session_day:
                    continue
            else:
                if selected_availability["specific_date"] != session_date:
                    continue

            session_start_time = session_start.time()
            session_end_time = session_end.time()

            session_is_covered = False

            for availability in availabilities:
                if availability["availability_id"] == availability_id:
                    if availability_data is None:
                        continue

                    current_is_recurring = is_recurring
                    current_day = day_of_week
                    current_date = specific_date
                    current_start = start_time
                    current_end = end_time
                else:
                    current_is_recurring = availability["is_recurring"]
                    current_day = availability["day_of_week"]
                    current_date = availability["specific_date"]
                    current_start = availability["start_time"]
                    current_end = availability["end_time"]

                if current_is_recurring:
                    applies_to_session = current_day == session_day
                else:
                    applies_to_session = current_date == session_date

                if not applies_to_session:
                    continue

                if (
                    current_start <= session_start_time
                    and current_end >= session_end_time
                ):
                    session_is_covered = True
                    break

            if not session_is_covered:
                return True

        return False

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

        # Check if updated time slot conflicts with other availabilities
        # scheduled sessions
        if self.has_availability_conflict(
            *availability_data,
            availability_id=selected_availability["availability_id"],
        ):
            print("\nThis availability overlaps with an existing entry.")
            return

        if self.has_scheduled_session_conflict(
            selected_availability["availability_id"],
            availability_data,
        ):
            print("\nThis change would affect an existing scheduled session.")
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

    def delete_availability(self):
        availabilities = db.get_specific_trainer_availability(self.user_id)

        if not availabilities:
            print("\nNo availability entries to delete.")
            return

        # Display current availabilities
        availabilities = self.print_availability_entries(
            availabilities,
            numbered=True,
        )

        # User picks availability to delete
        try:
            choice = int(input("\nSelect availability to delete (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(availabilities):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_availability = availabilities[choice - 1]

        # Check whether deleting the availability would affect scheduled sessions
        if self.has_scheduled_session_conflict(
            selected_availability["availability_id"],
            None,
        ):
            print(
                "\nThis availability cannot be deleted because an existing "
                "scheduled session depends on it."
            )
            return

        # Delete availability from db
        result = db.delete_trainer_availability(
            selected_availability["availability_id"],
        )

        if result:
            print("\nAvailability deleted successfully.")
        else:
            print("\nUnable to delete availability.")

    def lookup_member(self):
        print("\nMember Lookup")
        print("-------------")

        first_name = input("\nEnter member's first name: ").strip()
        last_name = input("Enter member's last name: ").strip()

        members = db.get_members_by_name(first_name, last_name)

        if not members:
            print("\nNo matching members found.")
            return

        print("\nMatching Members")
        print("----------------")

        for index, member in enumerate(members, start=1):
            print(f"{index}. {member['first_name']} {member['last_name']}")

        try:
            choice = int(input("\nSelect a member (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(members):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_member = members[choice - 1]

        role_specific_data = db.get_member(selected_member["user_id"])

        if role_specific_data is None:
            print("\nUnable to retrieve member profile.")
            return

        member = Member(
            selected_member["user_id"],
            selected_member["username"],
            selected_member["email"],
            selected_member["first_name"],
            selected_member["last_name"],
            role_specific_data["date_of_birth"],
        )

        member.print_profile()
