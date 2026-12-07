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

    # Sorts trainer availability data by day of the week and specific date, and
    # then prints it

    def print_availability_entries(
        self, availabilities, numbered=False, show_instructor_name=False
    ):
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

        print("\nRecurring Availability:")

        for day_index, day in enumerate(days):
            day_availabilities = [
                availability
                for availability in availabilities
                if availability["is_recurring"]
                and availability["day_of_week"] == day_index
            ]

            recurring_availabilities.extend(day_availabilities)

            if not day_availabilities:
                continue

            lines = []

            for availability in day_availabilities:
                start_time = self.format_time(availability["start_time"])
                end_time = self.format_time(availability["end_time"])

                line = f"{start_time}-{end_time}"

                if show_instructor_name:
                    trainer_user = db.get_trainer_user(
                        availability["trainer_id"]
                    )

                    if trainer_user:
                        trainer_name = (
                            f"{trainer_user['first_name']} "
                            f"{trainer_user['last_name']}"
                        )
                    else:
                        trainer_name = "Unknown Trainer"

                    line = f"{line} - {trainer_name}"

                if numbered:
                    line = f"{counter}. {line}"
                    counter += 1

                lines.append(line)

            print(f"{day}: {' | '.join(lines)}")

        specific_availabilities = [
            availability
            for availability in availabilities
            if not availability["is_recurring"]
            and availability["specific_date"] is not None
        ]

        print("\nSpecific Date Availability:")

        if specific_availabilities:
            for availability in specific_availabilities:
                specific_date = availability["specific_date"]
                start_time = self.format_time(availability["start_time"])
                end_time = self.format_time(availability["end_time"])

                line = (
                    f"{specific_date.strftime('%b %d')}: "
                    f"{start_time}-{end_time}"
                )

                if show_instructor_name:
                    trainer_user = db.get_trainer_user(
                        availability["trainer_id"]
                    )

                    if trainer_user:
                        trainer_name = (
                            f"{trainer_user['first_name']} "
                            f"{trainer_user['last_name']}"
                        )
                    else:
                        trainer_name = "Unknown Trainer"

                    line = f"{line} - {trainer_name}"

                if numbered:
                    line = f"{counter}. {line}"
                    counter += 1

                print(line)
        else:
            print("None")

        unknown_availabilities = [
            availability
            for availability in availabilities
            if not availability["is_recurring"]
            and availability["specific_date"] is None
        ]

        if unknown_availabilities:
            print("\nUnknown Date Availability:")

            for availability in unknown_availabilities:
                start_time = self.format_time(availability["start_time"])
                end_time = self.format_time(availability["end_time"])

                line = f"Unknown date: {start_time}-{end_time}"

                if show_instructor_name:
                    trainer_user = db.get_trainer_user(
                        availability["trainer_id"]
                    )

                    if trainer_user:
                        trainer_name = (
                            f"{trainer_user['first_name']} "
                            f"{trainer_user['last_name']}"
                        )
                    else:
                        trainer_name = "Unknown Trainer"

                    line = f"{line} - {trainer_name}"

                if numbered:
                    line = f"{counter}. {line}"
                    counter += 1

                print(line)

        # Returning sorted list to allow user selection when booking personal
        # training
        return (
            recurring_availabilities
            + specific_availabilities
            + unknown_availabilities
        )

    # Formats a time value as HH:MM
    def format_time(self, time_value):
        if isinstance(time_value, str):
            time_format = "%H:%M:%S" if len(time_value) == 8 else "%H:%M"
            time_value = datetime.strptime(time_value, time_format)

        return time_value.strftime("%H:%M")

    # Formats a datetime value as YYYY-MM-DD HH:MM
    def format_datetime(self, datetime_value):
        if isinstance(datetime_value, str):
            datetime_value = datetime.strptime(datetime_value, "%Y-%m-%d %H:%M:%S")

        return datetime_value.strftime("%Y-%m-%d %H:%M")
