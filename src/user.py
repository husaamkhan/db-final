from datetime import datetime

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
    def __init(self, dob):
        self.dob = dob

    def run(self):
        while True:
            self.view_dashboard()
            print("1. View Profile")
            print("2. View Metric History")
            print("3. View All Goals")
            print("4. View All Past Sessions")
            print("5. Logout")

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
                break
            else:
                print("\nInvalid option. Please try again.")

            # Wait for input so that user can see the result at the bottom of
            # the output
            input("\nPress Enter to continue...")

    # Gets and displays all of members health metrics
    def view_metric_history(self):
        metrics = db.get_health_metric(self.user_id)

        print("\nHealth Metric History")
        print("---------------------")

        if not metrics:
            print("No health metrics recorded yet.")
            return

        for metric in metrics:
            print(
                f"{metric['recorded_at']}: Weight: {metric['weight']} kg, "
                f"Heart Rate: {metric['heart_rate']} bpm"
            )

    # Gets and displays all of members goals
    def view_all_goals(self):
        goals = db.get_goals(self.user_id)

        print("\nAll Goals")
        print("---------")

        if not goals:
            print("No goals found.")
            return

        for goal in goals:
            print(
                f"{goal['created_at']}: "
                f"{goal['metric_type'].capitalize()} {goal['goal_type']} to "
                f"{goal['target_value']} - {goal['status'].capitalize()}"
            )

    # Gets and displays all upcoming sessions
    def view_upcoming_sessions(self):
        upcoming_classes = db.get_upcoming_classes(self.user_id)

        print("\nUpcoming Sessions")
        print("-----------------")

        if not upcoming_classes:
            print("No upcoming sessions.")
            return

        for class_entry in upcoming_classes:
            start_datetime = datetime.strptime(class_entry['start_time'], "%Y-%m-%d %H:%M:%S")
            date = start_datetime.date()
            start_time = start_datetime.time()
            end_time = datetime.strptime(class_entry['end_time'], "%Y-%m-%d %H:%M:%S").time()

            print(
                f"[{date}] {start_time} - {end_time}: "
                f"{class_entry["name"]} ({class_entry['session_type'].capitalize()})"
            )

    # Gets and displays all past sessions
    def view_past_sessions(self):
        past_classes = db.get_past_classes(self.user_id)

        print("\nPast Sessions")
        print("-------------")

        if not past_classes:
            print("No past sessions.")
            return

        for class_entry in past_classes:
            print(f"{class_entry['scheduled_at']}: {class_entry['type'].capitalize()}")

    # Gets all of members health metrics from db and returns the most recent one by date and time
    def get_latest_metric(self):
        metrics = db.get_health_metric(self.user_id)

        if not metrics:
            return None

        latest_metric = metrics[0]

        for metric in metrics:
            if metric["recorded_at"] > latest_metric["recorded_at"]:
                latest_metric = metric

        return latest_metric

    # Gets all of members goals from db and returns only the active ones
    def get_active_goals(self):
        goals = []

        for goal in db.get_goals(self.user_id):
            if goal["status"] == "active":
                goals.append(goal)

        return goals

    # Updates existing goal entry
    def update_goal(self):
        goals = self.get_active_goals()

        if not goals:
            print("\nNo active goals to update.")
            return

        print("\nSelect a Goal to Update")
        print("-----------------------")

        # Display list of goals, user picks by list item number
        for index, goal in enumerate(goals, start=1):
            print(
                f"{index}. {goal['metric_type'].capitalize()}: "
                f"{goal['goal_type']} to {goal['target_value']}"
            )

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
        metric_type = input("Metric type (weight/heart_rate): ").lower()
        if metric_type not in ["weight", "heart_rate"]:
            print("\nInvalid metric type.")
            return

        goal_type = input("Goal type (increase/decrease): ").lower()
        if goal_type not in ["increase", "decrease"]:
            print("\nInvalid goal type.")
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
        if db.update_goal(
            self.user_id, goal["goal_id"], metric_type, goal_type, target_value
        ):
            print("\nGoal updated successfully!")
        else:
            print("\nFailed to update goal.")

    # Gets new goal data from user and adds to db
    def add_goal(self):
        # Get goal data from user
        metric_type = input("\nMetric type (weight/heart_rate): ").lower()
        if metric_type not in ["weight", "heart_rate"]:
            print("\nInvalid metric type.")
            return

        goal_type = input("Goal type (increase/decrease): ").lower()
        if goal_type not in ["increase", "decrease"]:
            print("\nInvalid goal type.")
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
        if db.insert_goal(self.user_id, metric_type, goal_type, target_value):
            print("\nGoal added successfully!")
        else:
            print("\nFailed to add goal.")

    # Adds new health metric
    def update_metrics(self):
        try:
            weight = float(input("\nEnter weight (kg): "))
            heart_rate = int(input("Enter heart rate (bpm): "))

            if weight <= 0 or heart_rate <= 0:
                print("\nMeasurements must be positive.")
                return
        except ValueError:
            print("\nInvalid measurement.")
            return

        if db.insert_health_metric(self.user_id, weight, heart_rate):
            print("\nHealth metrics updated successfully!")
        else:
            print("\nFailed to update health metrics.")

    def view_profile(self):
        print("\nMember Profile")
        print("--------------")
        print(f"First Name: {self.first_name}")
        print(f"Last Name: {self.last_name}")
        print(f"E-Mail: {self.email}")
        print(f"Username: {self.username}")
        print(f"Date of birth: {self.dob}")

        latest_metric = self.get_latest_metric()

        if latest_metric is not None:
            print("\nLatest Health Metrics")
            print("---------------------")
            print(f"Weight: {latest_metric['weight']} kg")
            print(f"Heart Rate: {latest_metric['heart_rate']} bpm")
            print(f"Recorded At: {latest_metric['recorded_at']}")
        else:
            print("\nNo health metrics recorded yet.")

        print("\nActive Goals")
        print("------------")

        goals = self.get_active_goals()

        if goals:
            for goal in goals:
                print(
                    f"{goal['metric_type'].capitalize()}: {goal['goal_type']} to {goal['target_value']}"
                )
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
    def view_goals(self, goals):
        if goals:
            for goal in goals:
                print(f"{goal['goal_type'].capitalize()}: {goal['target_value']}")
        else:
            print("No goals.")

    # Displays member dashboard information
    def view_dashboard(self):
        print("\nMember Dashboard")
        print("----------------")

        # Latest health metrics
        latest_metric = self.get_latest_metric()

        print("\nLatest Health Statistics")
        print("------------------------")

        if latest_metric is not None:
            print(f"Weight: {latest_metric['weight']} kg")
            print(f"Heart Rate: {latest_metric['heart_rate']} bpm")
        else:
            print("No health metrics recorded yet.")

        # Active goals
        print("\nActive Goals")
        print("------------")

        goals = self.get_active_goals()
        self.view_goals(goals)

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
