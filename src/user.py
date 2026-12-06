from datetime import datetime, timedelta

import db_helpers as db


class User:
    def __init__(self, user_id, username, email, first_name, last_name):
        self.user_id = user_id
        self.username = username
        self.email = email
        self.first_name = first_name
        self.last_name = last_name

    def run(self):
        pass


class Member(User):
    def __init__(self, user_id, username, email, first_name, last_name, dob):
        super().__init__(user_id, username, email, first_name, last_name)
        self.dob = dob

    def run(self):
        while True:
            self.view_dashboard()
            print("1. View Profile")
            print("2. View Metric History")
            print("3. View All Goals")
            print("4. View All Past Sessions")
            print("5. Book a Class")
            print("6. Modify Booking")
            print("7. Update Profile")
            print("8. Logout")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.view_profile()
                continue  # Don't wait for input at end of while loop
            elif choice == "2":
                self.view_metric_history()
            elif choice == "3":
                self.view_all_goals()
            elif choice == "4":
                self.view_past_sessions()
            elif choice == "5":
                self.book_class()
            elif choice == "6":
                self.modify_booking()
            elif choice == "7":
                self.update_profile()
            elif choice == "8":
                break
            else:
                print("\nInvalid option. Please try again.")

            input("\nPress Enter to continue...")

    def modify_booking(self):
        print("\nModify Booking")
        print("1. Cancel a Booking")
        print("2. Reschedule Personal Training Session")
        print("0. Go Back")

        choice = input("\nSelect an option: ")

        if choice == "1":
            self.cancel_booking()
        elif choice == "2":
            self.reschedule_personal_training()
        elif choice == "0":
            return
        else:
            print("\nInvalid option. Please try again.")

    # Displays upcoming sessions and allows member to cancel a booking
    def cancel_booking(self):
        sessions = db.get_upcoming_classes(self.user_id)

        print("\nCancel a Booking")
        print("----------------")

        if not sessions:
            print("No upcoming sessions to cancel.")
            return

        self.print_session_entries(sessions, numbered=True)

        try:
            choice = int(input("\nSelect a session to cancel (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(sessions):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_class = sessions[choice - 1]

        if db.cancel_booking(self.user_id, selected_class["class_id"]):
            print("\nBooking cancelled successfully!")
        else:
            print("\nFailed to cancel booking.")

    # Displays booking options
    def book_class(self):
        while True:
            print("\nBook a Class")
            print("------------")
            print("1. Group Fitness")
            print("2. Register with a Trainer")
            print("3. Back")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.register_group_fitness()
            elif choice == "2":
                self.register_personal_training()
            elif choice == "3":
                break
            else:
                print("\nInvalid option. Please try again.")

    # Displays available group fitness classes and registers member
    def register_group_fitness(self):
        available_classes = db.get_available_group_fitness_classes(self.user_id)

        print("\nAvailable Group Fitness Classes")
        print("-------------------------------")

        if not available_classes:
            print("No available group fitness classes.")
            return

        self.print_session_entries(available_classes, numbered=True)

        try:
            choice = int(input("\nSelect a class (0 to cancel): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(available_classes):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_class = available_classes[choice - 1]

        # Check whether the member is already registered
        if db.is_member_registered(self.user_id, selected_class["class_id"]):
            print("\nYou are already registered for this class.")
            return

        # Check for scheduling conflicts
        if db.has_schedule_conflict(self.user_id, selected_class["class_id"]):
            print("\nYou already have another class scheduled during that time.")
            return

        # Check class capacity
        if db.is_class_full(selected_class["class_id"]):
            print("\nThis class is already full.")
            return

        # Display booking confirmation
        print("\nConfirm Group Fitness Registration")
        print("----------------------------------")
        self.print_session_entries([selected_class])

        confirmation = input("\nConfirm registration? (y/n): ").lower()

        if confirmation != "y":
            print("\nRegistration cancelled.")
            return

        # Register member
        result = db.register_member_for_class(self.user_id, selected_class["class_id"])

        if result:
            print("\nSuccessfully registered for the class!")
        else:
            print("\nUnable to register for the class.")

    # Gets and displays all of members health metrics
    def view_metric_history(self):
        metrics = db.get_health_metric(self.user_id)

        print("\nHealth Metric History")
        print("---------------------")

        if not metrics:
            print("No health metrics recorded yet.")
            return

        self.print_health_metrics(metrics)

    # Gets and displays all of members goals
    def view_all_goals(self):
        goals = db.get_goals(self.user_id)

        print("\nAll Goals")
        print("---------")

        if not goals:
            print("No goals found.")
            return

        self.print_goals(goals, True)

    def print_session_entries(self, sessions, numbered=False):
        if not sessions:
            print("No sessions.")
            return

        counter = 1
        for class_entry in sessions:
            start_datetime = datetime.strptime(
                class_entry["start_time"], "%Y-%m-%d %H:%M:%S"
            )
            end_datetime = datetime.strptime(
                class_entry["end_time"], "%Y-%m-%d %H:%M:%S"
            )

            date = start_datetime.date()
            start_time = start_datetime.strftime("%H:%M")
            end_time = end_datetime.strftime("%H:%M")

            line = (
                f"[{date}] {start_time} - {end_time}: "
                f"{class_entry['name']} ({class_entry['session_type'].capitalize()}) "
                f"- Room {class_entry['room_id']}"
            )

            if numbered:
                line = f"{counter}. {line}"
                counter += 1

            print(line)

    def select_personal_training_session(self):
        availabilities = db.get_trainer_availabilities()

        if not availabilities:
            print("\nNo trainer availability found.")
            return

        availabilities = self.print_availability_entries(availabilities, numbered=True)

        choice = input("\nSelect an availability (0 to go back): ")

        if choice == "0":
            return

        if not choice.isdigit() or not 1 <= int(choice) <= len(availabilities):
            print("\nInvalid selection.")
            return

        selected_availability = availabilities[int(choice) - 1]

        # Determine the date of the selected availability
        if selected_availability["is_recurring"]:
            current_date = datetime.now().date()
            current_day = (current_date.weekday() + 1) % 7

            days_until = (selected_availability["day_of_week"] - current_day) % 7

            selected_date = current_date + timedelta(days=days_until)

        else:
            selected_date = datetime.strptime(
                selected_availability["specific_date"], "%Y-%m-%d"
            ).date()

        # Generate one-hour booking slots
        availability_start = datetime.strptime(
            selected_availability["start_time"], "%H:%M:%S"
        ).time()
        availability_end = datetime.strptime(
            selected_availability["end_time"], "%H:%M:%S"
        ).time()

        booking_slots = []

        while True:
            start_datetime = datetime.combine(selected_date, availability_start)
            end_datetime = datetime.combine(selected_date, availability_end)

            current_datetime = datetime.now()

            daily_slots = []

            while start_datetime + timedelta(hours=1) <= end_datetime:
                slot_end = start_datetime + timedelta(hours=1)

                if start_datetime > current_datetime:
                    daily_slots.append(
                        {
                            "trainer_id": selected_availability["trainer_id"],
                            "start_time": start_datetime,
                            "end_time": slot_end,
                        }
                    )

                start_datetime = slot_end

            # Filter booking slots down to ones where the trainer is available
            booking_slots = db.get_available_trainer_slots(
                selected_availability["trainer_id"], daily_slots
            )

            if booking_slots or not selected_availability["is_recurring"]:
                break

            # Check the same availability in the following week
            selected_date += timedelta(days=7)

        if not booking_slots:
            print("\nNo booking slots available.")
            return

        # User selects 1 hour time slot
        print("\nAvailable Personal Training Sessions")
        for index, slot in enumerate(booking_slots, start=1):
            start_time = slot["start_time"].strftime("%H:%M")
            end_time = slot["end_time"].strftime("%H:%M")
            session_date = slot["start_time"].strftime("%Y-%m-%d")

            print(f"{index}. {session_date} - {start_time} - {end_time}")

        choice = input("\nSelect a session (0 to go back): ")

        if choice == "0":
            return

        if not choice.isdigit() or not 1 <= int(choice) <= len(booking_slots):
            print("\nInvalid selection.")
            return

        selected_slot = booking_slots[int(choice) - 1]

        if self.has_schedule_conflict(
            selected_slot["start_time"], selected_slot["end_time"]
        ):
            print("Selected time conflicts with one of your existing bookings!")
            return

        room_id = db.get_available_room(
            selected_slot["start_time"], selected_slot["end_time"]
        )

        if room_id is None:
            print("No available room for this time slot!")
            return

        # Get trainer's user information
        trainer_user = db.get_trainer_user(selected_slot["trainer_id"])

        # Confirm booking
        print("\nConfirm Personal Training Booking")
        print("---------------------------------")
        print(f"Trainer: {trainer_user['first_name']}")
        print(f"Date: {selected_slot['start_time'].strftime('%Y-%m-%d')}")
        print(
            f"Time: {selected_slot['start_time'].strftime('%H:%M')} - "
            f"{selected_slot['end_time'].strftime('%H:%M')}"
        )

        choice = input("\nConfirm booking? (y/n): ").lower()

        if choice != "y":
            print("\nBooking cancelled.")
            return

        return {
            "trainer_id": selected_slot["trainer_id"],
            "trainer_name": f"{trainer_user['first_name']} {trainer_user['last_name']}",
            "start_time": selected_slot["start_time"],
            "end_time": selected_slot["end_time"],
            "room_id": room_id,
        }

    def register_personal_training(self):
        # User selects training session
        session_data = self.select_personal_training_session()

        if not session_data:
            return

        # Insert selected session data into db
        result = db.insert_personal_training_session(
            self.user_id,
            session_data["trainer_id"],
            session_data["trainer_name"],
            session_data["start_time"],
            session_data["end_time"],
            session_data["room_id"],
        )

        if result:
            print("\nPersonal training session booked successfully.")
        else:
            print("\nUnable to book personal training session.")

    def reschedule_personal_training(self):
        print("\nReschedule Personal Training Session")
        print("------------------------------------")

        # Get member's upcoming sessions
        sessions = db.get_upcoming_classes(self.user_id)

        # Filter for scheduled personal training sessions
        personal_training_sessions = [
            session
            for session in sessions
            if session["session_type"] == "personal training"
            and session["status"] == "scheduled"
        ]

        if not personal_training_sessions:
            print("\nNo upcoming personal training sessions found.")
            return

        # Display existing bookings
        self.print_session_entries(personal_training_sessions, numbered=True)

        choice = input("\nSelect a session to reschedule (0 to go back): ")

        if choice == "0":
            return

        if not choice.isdigit() or not 1 <= int(choice) <= len(
            personal_training_sessions
        ):
            print("\nInvalid selection.")
            return

        selected_session = personal_training_sessions[int(choice) - 1]

        # User selects replacement session
        session_data = self.select_personal_training_session()

        if not session_data:
            return

        # Update existing session
        result = db.update_personal_training_session(
            selected_session["class_id"],
            session_data["trainer_id"],
            session_data["trainer_name"],
            session_data["start_time"],
            session_data["end_time"],
            session_data["room_id"],
        )

        if result:
            print("\nPersonal training session rescheduled successfully.")
        else:
            print("\nUnable to reschedule personal training session.")

    # Check if provided time range conflicts with any of the member's existing
    # bookings
    def has_schedule_conflict(self, start_time, end_time):
        for class_entry in db.get_upcoming_classes(self.user_id):
            class_start = datetime.strptime(
                class_entry["start_time"], "%Y-%m-%d %H:%M:%S"
            )
            class_end = datetime.strptime(class_entry["end_time"], "%Y-%m-%d %H:%M:%S")

            if start_time < class_end and end_time > class_start:
                return True

        return False

    # Sorts trainer availability data by day of the week and specific date, and
    # then prints it
    def print_availability_entries(self, availabilities, numbered=False):
        if not availabilities:
            print("No availability.")
            return

        days = [
            "Sunday",
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
        ]

        counter = 1
        recurring_availabilities = []

        print("\nRecurring Availability")
        for day_index, day in enumerate(days):
            day_availabilities = [
                availability
                for availability in availabilities
                if availability["is_recurring"]
                and availability["day_of_week"] == day_index
            ]

            recurring_availabilities.extend(day_availabilities)

            print(f"\n{day}:")
            if day_availabilities:
                for availability in day_availabilities:
                    start_time = datetime.strptime(
                        availability["start_time"], "%H:%M:%S"
                    ).strftime("%H:%M")
                    end_time = datetime.strptime(
                        availability["end_time"], "%H:%M:%S"
                    ).strftime("%H:%M")

                    trainer_user = db.get_trainer_user(availability["trainer_id"])

                    trainer_firstname = None
                    trainer_lastname = ""
                    if not trainer_user:
                        trainer_firstname = "Unknown Trainer"
                    else:
                        trainer_firstname = trainer_user["first_name"]
                        trainer_lastname = trainer_user["last_name"]

                    line = f"{trainer_firstname} {trainer_lastname}: {start_time} - {end_time}"

                    if numbered:
                        line = f"{counter}. {line}"
                        counter += 1

                    print(line)
            else:
                print("No availability.")

        specific_availabilities = [
            availability
            for availability in availabilities
            if not availability["is_recurring"]
            and availability["specific_date"] is not None
        ]

        print("\nSpecific Availability")
        for availability in specific_availabilities:
            specific_date = availability["specific_date"]

            start_time = datetime.strptime(
                availability["start_time"], "%H:%M:%S"
            ).strftime("%H:%M")
            end_time = datetime.strptime(availability["end_time"], "%H:%M:%S").strftime(
                "%H:%M"
            )

            line = f"[{specific_date}] {start_time} - {end_time}"

            if numbered:
                line = f"{counter}. {line}"
                counter += 1

            print(line)

        unknown_availabilities = [
            availability
            for availability in availabilities
            if not availability["is_recurring"]
            and availability["specific_date"] is None
        ]

        if unknown_availabilities:
            print("\nUnknown Date")
            for availability in unknown_availabilities:
                start_time = datetime.strptime(
                    availability["start_time"], "%H:%M:%S"
                ).strftime("%H:%M")
                end_time = datetime.strptime(
                    availability["end_time"], "%H:%M:%S"
                ).strftime("%H:%M")

                line = f"Unknown date - {start_time} - {end_time}"

                if numbered:
                    line = f"{counter}. {line}"
                    counter += 1

                print(line)

        # Returning sorted list to allow user selection when booking personal
        # training
        return (
            recurring_availabilities + specific_availabilities + unknown_availabilities
        )

    # Gets and displays all upcoming sessions
    def view_upcoming_sessions(self):
        upcoming_classes = db.get_upcoming_classes(self.user_id)

        print("\nUpcoming Sessions")
        print("-----------------")

        if not upcoming_classes:
            print("No upcoming sessions.")
            return

        self.print_session_entries(upcoming_classes)

    # Gets and displays all past sessions
    def view_past_sessions(self):
        past_classes = db.get_past_classes(self.user_id)

        print("\nPast Sessions")
        print("-------------")

        if not past_classes:
            print("No past sessions.")
            return

        self.print_session_entries(past_classes)

    # Updates member's personal details
    def update_profile(self):
        while True:
            print("\nUpdate Profile")
            print("--------------")
            print("1. First Name")
            print("2. Last Name")
            print("3. Email")
            print("4. Date of Birth")
            print("5. Back")

            choice = input("\nSelect an option: ")

            if choice == "1":
                value = input("Enter new first name: ")
                if db.update_user(self.user_id, first_name=value):
                    self.first_name = value
                    print("\nFirst name updated successfully!")

            elif choice == "2":
                value = input("Enter new last name: ")
                if db.update_user(self.user_id, last_name=value):
                    self.last_name = value
                    print("\nLast name updated successfully!")

            elif choice == "3":
                value = input("Enter new email: ")
                if db.update_user(self.user_id, email=value):
                    self.email = value
                    print("\nEmail updated successfully!")

            elif choice == "4":
                value = input("Enter new date of birth (YYYY-MM-DD): ")

                try:
                    datetime.strptime(value, "%Y-%m-%d")
                except ValueError:
                    print("\nInvalid date. Please use YYYY-MM-DD.")
                    continue

                # Dob stored in member, not user
                if db.update_member(self.user_id, date_of_birth=value):
                    self.dob = value
                    print("\nDate of birth updated successfully!")

            elif choice == "5":
                break

            else:
                print("\nInvalid option. Please try again.")

    # Updates existing goal entry
    def update_goal(self):
        goals = db.get_active_goals(self.user_id)

        if not goals:
            print("\nNo active goals to update.")
            return

        print("\nSelect a Goal to Update")
        print("-----------------------")

        # Display list of goals, user picks by list item number
        self.print_goals(goals, numbered=True)

        try:
            choice = int(input("\nSelect a goal: "))
            if choice < 1 or choice > len(goals):
                print("\nInvalid option.")
                return
        except ValueError:
            print("\nInvalid option.")
            return

        goal = goals[choice - 1]

        # Get goal data from user
        goal_type = input("Metric type (weight/heart_rate): ").lower()
        if goal_type not in ["weight", "heart_rate"]:
            print("\nInvalid metric type.")
            return

        try:
            target_value = float(input("Target value: "))
            if target_value <= 0:
                print("\nTarget value must be positive.")
                return
        except ValueError:
            print("\nInvalid target value.")
            return

        # Update goal in db
        if db.update_goal(self.user_id, goal["goal_id"], goal_type, target_value):
            print("\nGoal updated successfully!")
        else:
            print("\nFailed to update goal.")

    # Gets new goal data from user and adds to db
    def add_goal(self):
        # Get goal data from user
        goal_type = input("\nMetric type (weight/heart_rate): ").lower()
        if goal_type not in ["weight", "heart_rate"]:
            print("\nInvalid metric type.")
            return

        try:
            target_value = float(input("Target value: "))
            if target_value <= 0:
                print("\nTarget value must be positive.")
                return
        except ValueError:
            print("\nInvalid target value.")
            return

        # Insert goal data in db
        if db.insert_goal(self.user_id, goal_type, target_value):
            print("\nGoal added successfully!")
        else:
            print("\nFailed to add goal.")

    # Adds new health metric
    def update_metrics(self):
        try:
            weight = float(input("\nEnter weight (kg): "))
            heart_rate = int(input("Enter heart rate (bpm): "))
            body_fat_pct = float(input("Enter body fat percentage (%): "))
            height_cm = float(input("Enter height (cm): "))

            if (
                weight <= 0
                or heart_rate <= 0
                or body_fat_pct < 0
                or body_fat_pct > 100
                or height_cm <= 0
            ):
                print("\nInvalid measurements.")
                return

        except ValueError:
            print("\nInvalid measurement.")
            return

        if db.insert_health_metric(
            self.user_id, weight, heart_rate, body_fat_pct, height_cm
        ):
            print("\nHealth metrics updated successfully!")
        else:
            print("\nFailed to update health metrics.")

    def print_health_metrics(self, metrics):
        if not metrics:
            print("No metrics.")
            return

        for metric in metrics:
            print(
                f"{metric['recorded_at']}: Weight: {metric['weight']} kg, "
                f"Heart Rate: {metric['heart_rate']} bpm, "
                f"Body Fat: {metric['body_fat_pct']}%, "
                f"Height: {metric['height_cm']} cm"
            )

    def view_profile(self):
        print("\nMember Profile")
        print("--------------")
        print(f"First Name: {self.first_name}")
        print(f"Last Name: {self.last_name}")
        print(f"E-Mail: {self.email}")
        print(f"Username: {self.username}")
        print(f"Date of birth: {self.dob}")

        latest_metric = db.get_latest_metric(self.user_id)

        if latest_metric is not None:
            print("\nLatest Health Metrics")
            print("---------------------")

            self.print_health_metrics([latest_metric])

        else:
            print("\nNo health metrics recorded yet.")

        print("\nActive Goals")
        print("------------")

        goals = db.get_active_goals(self.user_id)

        if goals:
            self.print_goals(goals)
        else:
            print("No active goals.")

        print("\nProfile Options")
        print("---------------")
        print("1. Update Goal")
        print("2. Add Goal")
        print("3. Update Health Metrics")
        print("4. Back")

        choice = input("\nSelect an option: ")

        if choice == "1":
            self.update_goal()
        elif choice == "2":
            self.add_goal()
        elif choice == "3":
            self.update_metrics()
        elif choice == "4":
            return
        else:
            print("\nInvalid option. Please try again.")

    # Prints goals from provided list in specific format
    def print_goals(self, goals, show_status=False, numbered=False):
        counter = 1
        if goals:
            for goal in goals:
                metric = None
                if goal["goal_type"].upper() == "WEIGHT":
                    metric = "kg"
                else:
                    metric = "bpm"

                line = ""
                if not show_status:
                    line = f"{goal['goal_type'].capitalize()}: {goal['target_value']} {metric}"

                # Print with status (active/complete)
                else:
                    line = (
                        f"{goal['goal_type'].capitalize()}: "
                        f"{goal['target_value']} {metric} [{goal['status'].upper()}]"
                    )

                if numbered:
                    line = f"{counter}. {line}"
                    counter += 1

                print(line)
        else:
            print("No goals.")

    # Displays member dashboard information
    def view_dashboard(self):
        print("\nMember Dashboard")
        print("----------------")

        # Latest health metrics
        latest_metric = db.get_latest_metric(self.user_id)

        print("\nLatest Health Statistics")
        print("------------------------")

        if latest_metric is not None:
            self.print_health_metrics([latest_metric])

        else:
            print("No health metrics recorded yet.")

        # Active goals
        print("\nActive Goals")
        print("------------")

        goals = db.get_active_goals(self.user_id)
        self.print_goals(goals)

        # Past class count
        past_classes = db.get_past_classes(self.user_id)

        print("\nPast Classes")
        print("------------")
        print(f"Total: {len(past_classes)}")

        # Upcoming sessions
        self.view_upcoming_sessions()
        print()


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
