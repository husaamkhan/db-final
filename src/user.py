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

                    line = f"{start_time} - {end_time}"

                    if show_instructor_name:
                        trainer_user = db.get_trainer_user(availability["trainer_id"])

                        if trainer_user:
                            trainer_name = (
                                f"{trainer_user['first_name']} "
                                f"{trainer_user['last_name']}"
                            )
                        else:
                            trainer_name = "Unknown Trainer"

                        line = f"{trainer_name}: {line}"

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
