from datetime import date, datetime, time

import db_helpers as db
from user import *


class Admin(User):
    def run(self):
        while True:
            print("\nAdmin Dashboard")
            print("----------------")
            print("1. Manage Classes")
            print("2. Manage Maintenance Issues")
            print("3. Log Out")

            choice = input("\nSelect an option: ")

            if choice == "1":
                self.manage_classes()
            elif choice == "2":
                self.manage_maintenance_issues()
            elif choice == "3":
                break
            else:
                print("\nInvalid option. Please try again.")

            input("\nPress Enter to continue...")

    def manage_maintenance_issues(self):
        print("\nManage Maintenance Issues")
        print("-------------------------")
        print("1. View All Maintenance Issues")
        print("2. Log Maintenance Issue")
        print("3. Update Maintenance Issue")

        choice = input("\nSelect an option (0 to go back): ")

        if choice == "1":
            self.view_maintenance_issues()
        elif choice == "2":
            self.log_maintenance_issue()
        elif choice == "3":
            self.update_maintenance_issue()
        elif choice == "0":
            return
        else:
            print("\nInvalid option. Please try again.")

    def update_maintenance_issue(self):
        print("\nUpdate Maintenance Issue")
        print("------------------------")

        issues = db.get_all_maintenance_issues()

        if not issues:
            print("\nNo maintenance issues found.")
            return

        for index, issue in enumerate(issues, start=1):
            if issue["equipment_id"] is not None:
                equipment = db.get_equipment(issue["equipment_id"])
                item = f"Equipment: {equipment['name']}"
            else:
                item = f"Room: {issue['room_id']}"

            print(
                f"{index}. Issue {issue['issue_id']} - {item} "
                f"({issue['status'].replace('_', ' ').title()})"
            )
        try:
            choice = int(input("\nSelect an issue to update (0 to go back): "))
        except ValueError:
            print("\nInvalid selection.")
            return

        if choice == 0:
            return

        if choice < 1 or choice > len(issues):
            print("\nInvalid selection.")
            return

        selected_issue = issues[choice - 1]

        print("\nSelect New Status")
        print("-----------------")
        print("1. Open")
        print("2. In Progress")
        print("3. Resolved")

        status_choice = input("\nSelect a status (0 to go back): ")

        if status_choice == "0":
            return
        elif status_choice == "1":
            new_status = "open"
        elif status_choice == "2":
            new_status = "in_progress"
        elif status_choice == "3":
            new_status = "resolved"
        else:
            print("\nInvalid selection.")
            return

        print("\nConfirm Status Update")
        print("---------------------")
        print(f"Issue ID: {selected_issue['issue_id']}")
        print(f"Current Status: {selected_issue['status'].replace('_', ' ').title()}")
        print(f"New Status: {new_status.replace('_', ' ').title()}")

        confirmation = input("\nUpdate this issue? (y/n): ").strip().lower()

        if confirmation != "y":
            print("\nUpdate cancelled.")
            return

        if db.update_maintenance_issue(selected_issue["issue_id"], new_status):
            print("\nMaintenance issue updated successfully.")
        else:
            print("\nFailed to update maintenance issue.")

    def view_maintenance_issues(self):
        print("\nMaintenance Issues")
        print("------------------")

        issues = db.get_all_maintenance_issues()

        if not issues:
            print("\nNo maintenance issues found.")
            return

        for issue in issues:
            if issue["equipment_id"] is not None:
                equipment = db.get_equipment(issue["equipment_id"])
                item = f"Equipment: {equipment['name']}"
            else:
                item = f"Room: {issue['room_id']}"

            admin = None

            if issue["assigned_admin_id"] is not None:
                admin = db.get_user(issue["assigned_admin_id"])

            print(f"\nIssue ID: {issue['issue_id']}")
            print(item)
            print(f"Description: {issue['description']}")
            print(f"Status: {issue['status'].replace('_', ' ').title()}")

            if admin is not None:
                print(f"Assigned Admin: {admin['first_name']} {admin['last_name']}")
            else:
                print("Assigned Admin: Unassigned")

            if issue["resolved_at"] is not None:
                print(
                    f"Resolved At: {issue['resolved_at'].strftime('%b %d, %Y %H:%M')}"
                )

    def log_maintenance_issue(self):
        print("\nLog Maintenance Issue")
        print("---------------------")
        print("1. Equipment Issue")
        print("2. Room Issue")

        choice = input("\nSelect issue type (0 to go back): ")

        if choice == "0":
            return
        elif choice == "1":
            issue_type = "equipment"
            items = db.get_all_equipment()
            item_name_key = "name"
        elif choice == "2":
            issue_type = "room"
            items = db.get_all_rooms()
            item_name_key = "room_id"
        else:
            print("\nInvalid option. Please try again.")
            return

        if not items:
            print(f"\nNo {issue_type} found.")
            return

        print(f"\nAvailable {issue_type.title()}")

        for index, item in enumerate(items, start=1):
            print(f"{index}. {item[item_name_key]}")

        try:
            selection = int(input("\nSelect an item (0 to go back): "))
        except ValueError:
            print("\nInvalid selection.")
            return

        if selection == 0:
            return

        if selection < 1 or selection > len(items):
            print("\nInvalid selection.")
            return

        selected_item = items[selection - 1]

        description = input("\nEnter issue description: ").strip()

        if not description:
            print("\nIssue description cannot be empty.")
            return

        print("\nConfirm Maintenance Issue")
        print("-------------------------")
        print(f"Issue Type: {issue_type.title()}")
        print(f"Item: {selected_item[item_name_key]}")
        print(f"Description: {description}")

        confirmation = input("\nLog this issue? (y/n): ").strip().lower()

        if confirmation != "y":
            print("\nMaintenance issue cancelled.")
            return

        equipment_id = None
        room_id = None

        if issue_type == "equipment":
            equipment_id = selected_item["equipment_id"]
        else:
            room_id = selected_item["room_id"]

        if db.insert_maintenance_issue(
            equipment_id,
            room_id,
            self.user_id,
            description,
        ):
            print("\nMaintenance issue logged successfully.")
        else:
            print("\nFailed to log maintenance issue.")

    # Collects and validates the schedule, instructor, and room for a class
    def select_class_schedule(self, exclude_class_id=None):
        try:
            class_date = date.fromisoformat(input("\nEnter class date (YYYY-MM-DD): "))

            start_time = time.fromisoformat(input("Enter class start time (HH:MM): "))

            end_time = time.fromisoformat(input("Enter class end time (HH:MM): "))

        except ValueError:
            print("\nInvalid date or time format.")
            return None

        start_datetime = datetime.combine(class_date, start_time)
        end_datetime = datetime.combine(class_date, end_time)

        if start_datetime <= datetime.now():
            print("\nClass must be scheduled for a future date and time.")
            return None

        if end_datetime <= start_datetime:
            print("\nEnd time must be later than start time.")
            return None

        # Find trainers available for the selected time
        trainers = db.get_all_trainers()
        available_trainers = []

        for trainer in trainers:
            if db.is_trainer_available(
                trainer["user_id"],
                start_datetime,
                end_datetime,
                exclude_class_id=exclude_class_id,
            ):
                available_trainers.append(trainer)

        if not available_trainers:
            print("\nNo instructors are available for this time.")
            return None

        print("\nAvailable Instructors")
        print("---------------------")

        for index, trainer in enumerate(available_trainers, start=1):
            print(f"{index}. {trainer['first_name']} {trainer['last_name']}")

        try:
            choice = int(input("\nSelect an instructor (0 to go back): "))

            if choice == 0:
                return None

            if choice < 1 or choice > len(available_trainers):
                print("\nInvalid selection.")
                return None

        except ValueError:
            print("\nInvalid selection.")
            return None

        selected_trainer = available_trainers[choice - 1]

        # Find available rooms for the selected time
        available_rooms = db.get_available_rooms(
            start_datetime,
            end_datetime,
            exclude_class_id=exclude_class_id,
        )

        if not available_rooms:
            print("\nNo rooms are available for this time.")
            return None

        print("\nAvailable Rooms")
        print("----------------")

        for index, room_id in enumerate(available_rooms, start=1):
            room = db.get_room(room_id)
            print(f"{index}. Room {room_id} - Capacity: {room['capacity']}")

        try:
            choice = int(input("\nSelect a room (0 to go back): "))

            if choice == 0:
                return None

            if choice < 1 or choice > len(available_rooms):
                print("\nInvalid selection.")
                return None

        except ValueError:
            print("\nInvalid selection.")
            return None

        selected_room = available_rooms[choice - 1]

        return (
            start_datetime,
            end_datetime,
            selected_trainer,
            selected_room,
        )

    def create_new_class(self):
        print("\nCreate New Class")
        print("----------------")

        name = input("\nEnter class name: ").strip()

        if not name:
            print("\nClass name cannot be empty.")
            return

        schedule = self.select_class_schedule()

        if schedule is None:
            return

        start_datetime, end_datetime, selected_trainer, selected_room = schedule

        room = db.get_room(selected_room)
        capacity = room["capacity"]

        # Confirm new class details
        print("\nConfirm New Class")
        print("-----------------")
        print(f"Class Name: {name}")
        print(f"Date: {start_datetime.strftime('%b %d, %Y')}")
        print(
            f"Time: {start_datetime.strftime('%H:%M')} - "
            f"{end_datetime.strftime('%H:%M')}"
        )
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

        result = db.insert_group_fitness_class(
            name,
            selected_trainer["user_id"],
            start_datetime,
            end_datetime,
            selected_room,
            capacity,
            self.user_id,
        )

        if result:
            print("\nClass created successfully.")
        else:
            print("\nFailed to create class.")

    def update_class(self):
        print("\nUpdate Class Schedule")
        print("---------------------")

        classes = db.get_all_classes()
        scheduled_classes = []

        for class_entry in classes:
            if (
                class_entry["session_type"] == "group"
                and class_entry["status"] == "scheduled"
            ):
                scheduled_classes.append(class_entry)

        if not scheduled_classes:
            print("\nNo scheduled group fitness classes found.")
            return

        print("\nScheduled Group Fitness Classes")
        print("--------------------------------")

        for index, class_entry in enumerate(scheduled_classes, start=1):
            trainer = db.get_class_trainer(class_entry["session_id"])

            line = (
                f"\n{index}. {class_entry['name']} - "
                f"{class_entry['start_time'].strftime('%b %d, %Y %H:%M')}"
            )

            if trainer is not None:
                line += f" - Trainer: {trainer['first_name']} {trainer['last_name']}"
            else:
                line += " - Trainer: Unknown Trainer"

            print(line)

        try:
            choice = int(input("\nSelect a class to update (0 to go back): "))

            if choice == 0:
                return

            if choice < 1 or choice > len(scheduled_classes):
                print("\nInvalid selection.")
                return

        except ValueError:
            print("\nInvalid selection.")
            return

        selected_class = scheduled_classes[choice - 1]

        schedule = self.select_class_schedule(
            exclude_class_id=selected_class["session_id"]
        )

        if schedule is None:
            return

        start_datetime, end_datetime, selected_trainer, selected_room = schedule

        room = db.get_room(selected_room)

        if room is None:
            print("\nSelected room could not be found.")
            return

        registered_members = db.get_class_members(selected_class["session_id"])

        if len(registered_members) > room["capacity"]:
            print(
                f"\nCannot move this class to the selected room. "
                f"It has {len(registered_members)} registered members, "
                f"but the room only holds {room['capacity']}."
            )
            return

        # Confirm updated class details
        print("\nConfirm Class Schedule Update")
        print("-----------------------------")
        print(f"Class Name: {selected_class['name']}")
        print(f"Date: {start_datetime.strftime('%b %d, %Y')}")
        print(
            f"Time: {start_datetime.strftime('%H:%M')} - "
            f"{end_datetime.strftime('%H:%M')}"
        )
        print(
            f"Instructor: {selected_trainer['first_name']} "
            f"{selected_trainer['last_name']}"
        )
        print(f"Room: {selected_room}")

        print(f"Capacity: {room['capacity']}")

        confirmation = input("\nUpdate this class schedule? (y/n): ").strip().lower()

        if confirmation != "y":
            print("\nClass schedule update cancelled.")
            return

        result = db.update_group_fitness_class(
            selected_class["session_id"],
            selected_trainer["user_id"],
            start_datetime,
            end_datetime,
            selected_room,
        )

        if result:
            print("\nClass schedule updated successfully.")
        else:
            print("\nFailed to update class schedule.")

    def manage_classes(self):
        print("\nManage Classes")
        print("--------------")
        print("1. Create New Class")
        print("2. Update Class")

        choice = input("\nSelect an option (0 to go back): ")

        if choice == "1":
            self.create_new_class()
        elif choice == "2":
            self.update_class()
        elif choice == "0":
            return
        else:
            print("\nInvalid option. Please try again.")
