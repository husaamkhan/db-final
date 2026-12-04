import db_helpers as db

class User:
    def __init__(self, user_id, username, first_name, last_name):
        self.user_id = user_id
        self.username = username
        self.first_name = first_name
        self.last_name = last_name

    def run(self):
        pass


class Member(User):
    def run(self):
        while True:
            self.view_dashboard()
            break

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

    def view_profile(self):
        print("\nMember Profile")
        print("--------------")
        print(f"First Name: {self.first_name}")
        print(f"Last Name: {self.last_name}")
        print(f"Username: {self.username}")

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
