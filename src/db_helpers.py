from datetime import date, datetime, time

import mock_db
from user_roles import Role

# ========================================================================
# USER HELPER FUNCTIONS
# ========================================================================


# Returns a user by ID
def get_user(user_id):
    for user in mock_db.users:
        if user["user_id"] == user_id:
            return user

    return None


def get_members_by_name(first_name, last_name):
    matching_members = []

    for user in mock_db.users:
        if (
            user["first_name"].lower() == first_name.lower()
            and user["last_name"].lower() == last_name.lower()
        ):
            for member in mock_db.members:
                if member["user_id"] == user["user_id"]:
                    matching_members.append(user)
                    break

    return matching_members


def get_user_by_email(email):
    for user in mock_db.users:
        if user["email"].lower() == email.lower():
            return user
    return None


def get_user_by_username(username):
    for user in mock_db.users:
        if user["username"] == username:
            return user

    return None


def get_user_password(user_id):
    for user in mock_db.users:
        if user["user_id"] == user_id:
            return user["password"]

    return None


def get_user_role(user_id):
    for member in mock_db.members:
        if member["user_id"] == user_id:
            return Role.MEMBER

    for trainer in mock_db.trainers:
        if trainer["user_id"] == user_id:
            return Role.TRAINER

    for admin in mock_db.admins:
        if admin["user_id"] == user_id:
            return Role.ADMIN

    return None


def validate_credentials(username, password):
    user = get_user_by_username(username)

    if user is None:
        return None

    if user["password"] != password:
        return None

    return user


def get_member(user_id):
    for member in mock_db.members:
        if member["user_id"] == user_id:
            return member

    return None


def get_trainer(user_id):
    for trainer in mock_db.trainers:
        if trainer["user_id"] == user_id:
            return trainer

    return None


def get_admin(user_id):
    for admin in mock_db.admins:
        if admin["user_id"] == user_id:
            return admin

    return None


def insert_member(username, password, first_name, last_name, email, dob):
    if get_user_by_username(username) is not None:
        print("Username taken!")
        return False

    if get_user_by_email(email) is not None:
        print("Email taken!")
        return False

    if isinstance(dob, str):
        dob = date.fromisoformat(dob)

    user_id = mock_db.next_user_id

    mock_db.users.append(
        {
            "user_id": user_id,
            "username": username,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
        }
    )

    mock_db.members.append({"user_id": user_id, "date_of_birth": dob})

    mock_db.next_user_id += 1
    return True


# Updates user details
def update_user(user_id, **updates):
    for user in mock_db.users:
        if user["user_id"] == user_id:
            user.update(updates)
            return True

    return False


# Updates member details
def update_member(user_id, **updates):
    if "date_of_birth" in updates and isinstance(updates["date_of_birth"], str):
        updates["date_of_birth"] = date.fromisoformat(updates["date_of_birth"])

    for member in mock_db.members:
        if member["user_id"] == user_id:
            member.update(updates)
            return True

    return False


# Returns all trainer availabilities
def get_trainer_availabilities():
    return mock_db.trainer_availabilities


# Returns all availabilities for a specific trainer
def get_specific_trainer_availability(trainer_id):
    trainer_availabilities = []

    for availability in mock_db.trainer_availabilities:
        if availability["trainer_id"] == trainer_id:
            trainer_availabilities.append(availability)

    return trainer_availabilities


# Returns the user data associated with a trainer
def get_trainer_user(trainer_id):
    trainer_user_id = None

    for trainer in mock_db.trainers:
        if trainer["user_id"] == trainer_id:
            trainer_user_id = trainer["user_id"]
            break

    if trainer_user_id is None:
        return None

    for user in mock_db.users:
        if user["user_id"] == trainer_user_id:
            return user

    return None


def get_all_trainers():
    trainers = []

    for trainer in mock_db.trainers:
        for user in mock_db.users:
            if user["user_id"] == trainer["user_id"]:
                trainers.append(user)
                break

    return trainers


# ========================================================================
# HEALTH METRIC HELPER FUNCTIONS
# ========================================================================


def get_health_metric(user_id):
    metrics = []

    for metric in mock_db.health_metrics:
        if metric["user_id"] == user_id:
            metrics.append(metric)

    return metrics


# Returns the most recent health metric by date and time
def get_latest_metric(user_id):
    metrics = get_health_metric(user_id)

    if not metrics:
        return None

    latest_metric = metrics[0]

    for metric in metrics:
        if metric["recorded_at"] > latest_metric["recorded_at"]:
            latest_metric = metric

    return latest_metric


def insert_health_metric(user_id, weight, heart_rate, body_fat_pct, height_cm):
    metric_id = mock_db.next_metric_id

    mock_db.health_metrics.append(
        {
            "metric_id": metric_id,
            "user_id": user_id,
            "weight": weight,
            "heart_rate": heart_rate,
            "body_fat_pct": body_fat_pct,
            "height_cm": height_cm,
            "recorded_at": datetime.now(),
        }
    )

    mock_db.next_metric_id += 1
    return True


# ========================================================================
# GOAL HELPER FUNCTIONS
# ========================================================================


def get_goals(user_id):
    goals = []

    for goal in mock_db.goals:
        if goal["user_id"] == user_id:
            goals.append(goal)

    return goals


# Gets all of members goals from db and returns only the active ones
def get_active_goals(user_id):
    goals = []

    for goal in get_goals(user_id):
        if goal["status"] == "active":
            goals.append(goal)

    return goals


def insert_goal(user_id, goal_type, target_value):
    goal_id = mock_db.next_goal_id

    mock_db.goals.append(
        {
            "goal_id": goal_id,
            "user_id": user_id,
            "goal_type": goal_type,
            "target_value": target_value,
            "created_at": datetime.now(),
            "status": "active",
        }
    )

    mock_db.next_goal_id += 1
    return True


def update_goal(user_id, goal_id, goal_type=None, target_value=None, status=None):
    for goal in mock_db.goals:
        if goal["goal_id"] == goal_id and goal["user_id"] == user_id:
            if goal_type is not None:
                goal["goal_type"] = goal_type

            if target_value is not None:
                goal["target_value"] = target_value

            if status is not None:
                goal["status"] = status

            return True

    return False


# ========================================================================
# CLASS HELPER FUNCTIONS
# ========================================================================


# Gets all class registrations for a given user
def get_taking(user_id):
    taking = []

    for entry in mock_db.taking:
        if entry["user_id"] == user_id:
            taking.append(entry)

    return taking


# Gets all upcoming classes for a given user
def get_upcoming_classes(user_id):
    taking = get_taking(user_id)
    upcoming_classes = []
    current_time = datetime.now()

    for entry in taking:
        for class_entry in mock_db.classes:
            if (
                entry["class_id"] == class_entry["class_id"]
                and class_entry["start_time"] > current_time
            ):
                upcoming_classes.append(class_entry)

    return upcoming_classes


# Gets all past classes for a given user
def get_past_classes(user_id):
    taking = get_taking(user_id)
    past_classes = []
    current_time = datetime.now()

    for entry in taking:
        for class_entry in mock_db.classes:
            if (
                entry["class_id"] == class_entry["class_id"]
                and class_entry["end_time"] < current_time
            ):
                past_classes.append(class_entry)

    return past_classes


# Gets available upcoming group fitness classes
def get_available_group_fitness_classes(user_id):
    available_classes = []
    current_time = datetime.now()
    registered_classes = get_taking(user_id)

    for class_entry in mock_db.classes:
        if (
            class_entry["session_type"] != "group fitness"
            or class_entry["status"] != "scheduled"
            or class_entry["start_time"] <= current_time
        ):
            continue

        # Exclude classes the member is already registered for
        if any(
            entry["class_id"] == class_entry["class_id"] for entry in registered_classes
        ):
            continue

        # Check whether the class has available capacity
        registration_count = sum(
            1
            for entry in mock_db.taking
            if entry["class_id"] == class_entry["class_id"]
        )

        if registration_count < class_entry["capacity"]:
            available_classes.append(class_entry)

    return available_classes


# Checks whether a member is already registered for a class
def is_member_registered(user_id, class_id):
    registered_classes = get_taking(user_id)

    for entry in registered_classes:
        if entry["class_id"] == class_id:
            return True

    return False


# Checks whether a class conflicts with the member's schedule
def has_schedule_conflict(user_id, class_id):
    selected_class = None

    for class_entry in mock_db.classes:
        if class_entry["class_id"] == class_id:
            selected_class = class_entry
            break

    if selected_class is None:
        return False

    selected_start = selected_class["start_time"]
    selected_end = selected_class["end_time"]

    registered_classes = get_taking(user_id)

    for entry in registered_classes:
        for class_entry in mock_db.classes:
            if (
                class_entry["class_id"] == entry["class_id"]
                and class_entry["class_id"] != class_id
            ):
                existing_start = class_entry["start_time"]
                existing_end = class_entry["end_time"]

                if selected_start < existing_end and selected_end > existing_start:
                    return True

    return False


# Checks whether a class has reached its registration capacity
def is_class_full(class_id):
    selected_class = None

    for class_entry in mock_db.classes:
        if class_entry["class_id"] == class_id:
            selected_class = class_entry
            break

    if selected_class is None:
        return True

    registration_count = 0

    for entry in mock_db.taking:
        if entry["class_id"] == class_id:
            registration_count += 1

    return registration_count >= selected_class["capacity"]


# Registers a member for a class
def register_member_for_class(user_id, class_id):
    mock_db.taking.append(
        {
            "user_id": user_id,
            "class_id": class_id,
        }
    )

    return True


# Cancels a user's booking for a class
def cancel_booking(user_id, class_id):
    for entry in mock_db.taking:
        if entry["user_id"] == user_id and entry["class_id"] == class_id:
            mock_db.taking.remove(entry)
            return True

    return False


# Filters provided booking slots down to ones where trainer is available
def get_available_trainer_slots(trainer_id, booking_slots, exclude_class_id=None):
    available_slots = []

    for slot in booking_slots:
        start_time = slot["start_time"]
        end_time = slot["end_time"]

        is_available = True

        for lead in mock_db.leads:
            if lead["trainer_id"] == trainer_id:
                for class_entry in mock_db.classes:
                    if (
                        class_entry["class_id"] == lead["class_id"]
                        and class_entry["class_id"] != exclude_class_id
                        and class_entry["status"] == "scheduled"
                    ):
                        class_start = class_entry["start_time"]
                        class_end = class_entry["end_time"]

                        if start_time < class_end and end_time > class_start:
                            is_available = False
                            break

                if not is_available:
                    break

        if is_available:
            available_slots.append(slot)

    return available_slots


def get_available_room(start_time, end_time):
    # Find an available room
    for candidate_room in range(101, 111):
        room_available = True

        for class_entry in mock_db.classes:
            if (
                class_entry["status"] == "scheduled"
                and class_entry["room_id"] == candidate_room
            ):
                class_start = class_entry["start_time"]
                class_end = class_entry["end_time"]

                if start_time < class_end and end_time > class_start:
                    room_available = False
                    break

        if room_available:
            return candidate_room

    return None


def insert_group_fitness_class(
    name, trainer_id, start_time, end_time, room_id, capacity
):
    class_id = mock_db.next_class_id

    mock_db.classes.append(
        {
            "class_id": class_id,
            "name": name,
            "session_type": "group fitness",
            "status": "scheduled",
            "capacity": capacity,
            "room_id": room_id,
            "start_time": start_time,
            "end_time": end_time,
        }
    )

    mock_db.leads.append(
        {
            "trainer_id": trainer_id,
            "class_id": class_id,
        }
    )

    mock_db.next_class_id += 1

    return True


# Takes personal training booking data and inserts into Sessions table
def insert_personal_training_session(
    user_id, trainer_id, trainer_name, start_time, end_time, room_id
):
    # Create personal training session
    class_id = mock_db.next_class_id

    mock_db.classes.append(
        {
            "class_id": class_id,
            "name": f"Training with {trainer_name}",
            "session_type": "personal training",
            "status": "scheduled",
            "capacity": 1,
            "room_id": room_id,
            "start_time": start_time,
            "end_time": end_time,
        }
    )

    # Associate the member with the session
    mock_db.taking.append(
        {
            "user_id": user_id,
            "class_id": class_id,
        }
    )

    # Associate the trainer with the session
    mock_db.leads.append(
        {
            "trainer_id": trainer_id,
            "class_id": class_id,
        }
    )

    mock_db.next_class_id += 1

    return True


# Updates an existing personal training session
def update_personal_training_session(
    class_id, trainer_id, trainer_name, start_time, end_time, room_id
):
    for class_entry in mock_db.classes:
        if class_entry["class_id"] == class_id:
            class_entry["name"] = f"Training with {trainer_name}"
            class_entry["start_time"] = start_time
            class_entry["end_time"] = end_time
            class_entry["room_id"] = room_id

            for lead in mock_db.leads:
                if lead["class_id"] == class_id:
                    lead["trainer_id"] = trainer_id
                    return True

            mock_db.leads.append(
                {
                    "trainer_id": trainer_id,
                    "class_id": class_id,
                }
            )

            return True

    return False


# Returns all upcoming sessions for a specific trainer
def get_upcoming_trainer_sessions(trainer_id):
    trainer_sessions = []
    current_time = datetime.now()

    for lead in mock_db.leads:
        if lead["trainer_id"] == trainer_id:
            for class_entry in mock_db.classes:
                if (
                    class_entry["class_id"] == lead["class_id"]
                    and class_entry["status"] == "scheduled"
                    and class_entry["start_time"] >= current_time
                ):
                    trainer_sessions.append(class_entry)

    return trainer_sessions


# Returns all members registered for a class
def get_class_members(class_id):
    members = []

    for registration in mock_db.taking:
        if registration["class_id"] == class_id:
            for user in mock_db.users:
                if user["user_id"] == registration["user_id"]:
                    members.append(user)
                    break

    return members


# Updates an existing trainer availability
def update_trainer_availability(
    availability_id,
    is_recurring,
    day_of_week,
    specific_date,
    start_time,
    end_time,
):
    if isinstance(specific_date, str):
        specific_date = date.fromisoformat(specific_date)

    if isinstance(start_time, str):
        start_time = time.fromisoformat(start_time)

    if isinstance(end_time, str):
        end_time = time.fromisoformat(end_time)

    for availability in mock_db.trainer_availabilities:
        if availability["availability_id"] == availability_id:
            availability["is_recurring"] = is_recurring
            availability["day_of_week"] = day_of_week
            availability["specific_date"] = specific_date
            availability["start_time"] = start_time
            availability["end_time"] = end_time

            return True

    return False


# Inserts a trainer availability
def insert_trainer_availability(
    trainer_id,
    is_recurring,
    day_of_week,
    specific_date,
    start_time,
    end_time,
):
    if isinstance(specific_date, str):
        specific_date = date.fromisoformat(specific_date)

    if isinstance(start_time, str):
        start_time = time.fromisoformat(start_time)

    if isinstance(end_time, str):
        end_time = time.fromisoformat(end_time)

    availability_id = mock_db.next_availability_id

    mock_db.trainer_availabilities.append(
        {
            "availability_id": availability_id,
            "trainer_id": trainer_id,
            "is_recurring": is_recurring,
            "day_of_week": day_of_week,
            "specific_date": specific_date,
            "start_time": start_time,
            "end_time": end_time,
        }
    )

    mock_db.next_availability_id += 1

    return True


def delete_trainer_availability(availability_id):
    for index, availability in enumerate(mock_db.trainer_availabilities):
        if availability["availability_id"] == availability_id:
            del mock_db.trainer_availabilities[index]
            return True

    return False


# Checks whether a trainer is available for a given time slot
def is_trainer_available(
    trainer_id, start_datetime, end_datetime, exclude_class_id=None
):
    class_date = start_datetime.date()
    start_time = start_datetime.time()
    end_time = end_datetime.time()

    day_of_week = (class_date.weekday() + 1) % 7

    availabilities = get_specific_trainer_availability(trainer_id)

    has_matching_availability = False

    for availability in availabilities:
        if availability["is_recurring"]:
            if availability["day_of_week"] != day_of_week:
                continue
        else:
            if availability["specific_date"] != class_date:
                continue

        if (
            availability["start_time"] <= start_time
            and availability["end_time"] >= end_time
        ):
            has_matching_availability = True
            break

    if not has_matching_availability:
        return False

    booking_slots = [
        {
            "start_time": start_datetime,
            "end_time": end_datetime,
        }
    ]

    available_slots = get_available_trainer_slots(
        trainer_id, booking_slots, exclude_class_id
    )

    return len(available_slots) > 0


def get_available_rooms(start_time, end_time, exclude_class_id=None):
    available_rooms = []

    for candidate_room in range(101, 111):
        room_available = True

        for class_entry in mock_db.classes:
            if (
                class_entry["class_id"] != exclude_class_id
                and class_entry["status"] == "scheduled"
                and class_entry["room_id"] == candidate_room
            ):
                class_start = class_entry["start_time"]
                class_end = class_entry["end_time"]

                if start_time < class_end and end_time > class_start:
                    room_available = False
                    break

        if room_available:
            available_rooms.append(candidate_room)

    return available_rooms


def get_all_classes():
    return mock_db.classes


def update_group_fitness_class(class_id, trainer_id, start_time, end_time, room_id):
    for class_entry in mock_db.classes:
        if (
            class_entry["class_id"] == class_id
            and class_entry["session_type"] == "group fitness"
        ):
            class_entry["start_time"] = start_time
            class_entry["end_time"] = end_time
            class_entry["room_id"] = room_id

            for lead in mock_db.leads:
                if lead["class_id"] == class_id:
                    lead["trainer_id"] = trainer_id
                    return True

            mock_db.leads.append(
                {
                    "trainer_id": trainer_id,
                    "class_id": class_id,
                }
            )
            return True

    return False


# Returns the trainer associated with a class
def get_class_trainer(class_id):
    for lead in mock_db.leads:
        if lead["class_id"] == class_id:
            return get_trainer_user(lead["trainer_id"])

    return None


# ========================================================================
# MAINTENANCE/EQUIPMENT HELPER FUNCTIONS
# ========================================================================


# Returns all equipment
def get_all_equipment():
    return mock_db.equipment


# Inserts a new maintenance issue
def insert_maintenance_issue(equipment_id, room_id, assigned_admin_id, description):
    issue_id = mock_db.next_issue_id

    mock_db.maintenance_issues.append(
        {
            "issue_id": issue_id,
            "equipment_id": equipment_id,
            "room_id": room_id,
            "assigned_admin_id": assigned_admin_id,
            "description": description,
            "status": "open",
            "resolved_at": None,
        }
    )

    mock_db.next_issue_id += 1

    return True


# Returns all maintenance issues
def get_all_maintenance_issues():
    return mock_db.maintenance_issues


# Returns equipment by ID
def get_equipment(equipment_id):
    for equipment_entry in mock_db.equipment:
        if equipment_entry["equipment_id"] == equipment_id:
            return equipment_entry

    return None


# Returns all rooms
def get_all_rooms():
    return mock_db.rooms


# Updates the status of a maintenance issue
def update_maintenance_issue(issue_id, status):
    valid_statuses = ["open", "in_progress", "resolved"]

    if status not in valid_statuses:
        return False

    for issue in mock_db.maintenance_issues:
        if issue["issue_id"] == issue_id:
            issue["status"] = status

            if status == "resolved":
                issue["resolved_at"] = datetime.now()
            else:
                issue["resolved_at"] = None

            return True

    return False
