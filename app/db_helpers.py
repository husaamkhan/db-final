from datetime import date, datetime, time

from psycopg import sql

from db import get_connection
from user_roles import Role

# ========================================================================
# USER HELPER FUNCTIONS
# ========================================================================


# Returns a user by ID
def get_user(user_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM app_user WHERE user_id = %s",
            (user_id,),
        ).fetchone()


# Returns members matching a first and last name
def get_members_by_name(first_name, last_name):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT u.*
            FROM app_user u
            JOIN member m ON m.user_id = u.user_id
            WHERE LOWER(u.first_name) = LOWER(%s)
              AND LOWER(u.last_name) = LOWER(%s)
            """,
            (first_name, last_name),
        ).fetchall()


def get_user_by_email(email):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM app_user WHERE LOWER(email) = LOWER(%s)",
            (email,),
        ).fetchone()


def get_user_by_username(username):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM app_user WHERE username = %s",
            (username,),
        ).fetchone()


def get_user_password(user_id):
    with get_connection() as conn:
        result = conn.execute(
            "SELECT password FROM app_user WHERE user_id = %s",
            (user_id,),
        ).fetchone()

    return result["password"] if result else None


def get_user_role(user_id):
    with get_connection() as conn:
        if conn.execute(
            "SELECT 1 FROM member WHERE user_id = %s",
            (user_id,),
        ).fetchone():
            return Role.MEMBER

        if conn.execute(
            "SELECT 1 FROM trainer WHERE user_id = %s",
            (user_id,),
        ).fetchone():
            return Role.TRAINER

        if conn.execute(
            "SELECT 1 FROM admin_staff WHERE user_id = %s",
            (user_id,),
        ).fetchone():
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
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM member WHERE user_id = %s",
            (user_id,),
        ).fetchone()


def get_trainer(user_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM trainer WHERE user_id = %s",
            (user_id,),
        ).fetchone()


def get_admin(user_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM admin_staff WHERE user_id = %s",
            (user_id,),
        ).fetchone()


def insert_member(username, password, first_name, last_name, email, dob):
    if get_user_by_username(username) is not None:
        print("Username taken!")
        return False

    if get_user_by_email(email) is not None:
        print("Email taken!")
        return False

    if isinstance(dob, str):
        dob = date.fromisoformat(dob)

    with get_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO app_user (
                username, password, first_name, last_name, email
            )
            VALUES (%s, %s, %s, %s, %s)
            RETURNING user_id
            """,
            (username, password, first_name, last_name, email),
        ).fetchone()

        conn.execute(
            """
            INSERT INTO member (user_id, date_of_birth)
            VALUES (%s, %s)
            """,
            (result["user_id"], dob),
        )

    return True


# Updates user details
def update_user(user_id, **updates):
    allowed_columns = {
        "username",
        "password",
        "email",
        "first_name",
        "last_name",
    }

    if not updates or not set(updates).issubset(allowed_columns):
        return False

    columns = list(updates.keys())

    query = sql.SQL("UPDATE app_user SET {} WHERE user_id = %s").format(
        sql.SQL(", ").join(
            sql.SQL("{} = %s").format(sql.Identifier(column)) for column in columns
        )
    )

    values = [updates[column] for column in columns]
    values.append(user_id)

    with get_connection() as conn:
        result = conn.execute(query, values)

    return result.rowcount > 0


# Updates member details
def update_member(user_id, **updates):
    allowed_columns = {"date_of_birth"}

    if not updates or not set(updates).issubset(allowed_columns):
        return False

    if "date_of_birth" in updates and isinstance(updates["date_of_birth"], str):
        updates["date_of_birth"] = date.fromisoformat(updates["date_of_birth"])

    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE member
            SET date_of_birth = %s
            WHERE user_id = %s
            """,
            (updates["date_of_birth"], user_id),
        )

    return result.rowcount > 0


# Returns all trainer availabilities
def get_trainer_availabilities():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM trainer_availability ORDER BY availability_id"
        ).fetchall()


# Returns all availabilities for a specific trainer
def get_specific_trainer_availability(trainer_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM trainer_availability
            WHERE trainer_id = %s
            ORDER BY availability_id
            """,
            (trainer_id,),
        ).fetchall()


# Returns the user data associated with a trainer
def get_trainer_user(trainer_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT u.*
            FROM app_user u
            JOIN trainer t ON t.user_id = u.user_id
            WHERE t.user_id = %s
            """,
            (trainer_id,),
        ).fetchone()


def get_all_trainers():
    with get_connection() as conn:
        return conn.execute("""
            SELECT u.*
            FROM app_user u
            JOIN trainer t ON t.user_id = u.user_id
            ORDER BY u.user_id
            """).fetchall()


# Inserts a new trainer availability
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

    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO trainer_availability (
                trainer_id, is_recurring, day_of_week,
                specific_date, start_time, end_time
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                trainer_id,
                is_recurring,
                day_of_week,
                specific_date,
                start_time,
                end_time,
            ),
        )

    return True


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

    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE trainer_availability
            SET is_recurring = %s,
                day_of_week = %s,
                specific_date = %s,
                start_time = %s,
                end_time = %s
            WHERE availability_id = %s
            """,
            (
                is_recurring,
                day_of_week,
                specific_date,
                start_time,
                end_time,
                availability_id,
            ),
        )

    return result.rowcount > 0


# Deletes an existing trainer availability
def delete_trainer_availability(availability_id):
    with get_connection() as conn:
        result = conn.execute(
            """
            DELETE FROM trainer_availability
            WHERE availability_id = %s
            """,
            (availability_id,),
        )

    return result.rowcount > 0


# ========================================================================
# HEALTH METRIC HELPER FUNCTIONS
# ========================================================================


def get_health_metric(user_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM health_metric
            WHERE member_id = %s
            ORDER BY metric_id
            """,
            (user_id,),
        ).fetchall()


# Returns the most recent health metric by date and time
def get_latest_metric(user_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM health_metric
            WHERE member_id = %s
            ORDER BY recorded_at DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()


def insert_health_metric(user_id, weight, heart_rate, body_fat_pct, height_cm):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO health_metric (
                member_id, weight_kg, heart_rate,
                body_fat_pct, height_cm
            )
            VALUES (%s, %s, %s, %s, %s)
            """,
            (user_id, weight, heart_rate, body_fat_pct, height_cm),
        )

    return True


# ========================================================================
# GOAL HELPER FUNCTIONS
# ========================================================================


def get_goals(user_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM fitness_goal
            WHERE member_id = %s
            ORDER BY goal_id
            """,
            (user_id,),
        ).fetchall()


# Gets all of members goals from db and returns only the active ones
def get_active_goals(user_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM fitness_goal
            WHERE member_id = %s
              AND status = 'active'
            ORDER BY goal_id
            """,
            (user_id,),
        ).fetchall()


def insert_goal(user_id, goal_type, target_value):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO fitness_goal (
                member_id, goal_type, target_value
            )
            VALUES (%s, %s, %s)
            """,
            (user_id, goal_type, target_value),
        )

    return True


def update_goal(user_id, goal_id, goal_type=None, target_value=None, status=None):
    updates = {}

    if goal_type is not None:
        updates["goal_type"] = goal_type

    if target_value is not None:
        updates["target_value"] = target_value

    if status is not None:
        updates["status"] = status

    with get_connection() as conn:
        if not updates:
            result = conn.execute(
                """
                SELECT 1
                FROM fitness_goal
                WHERE goal_id = %s AND member_id = %s
                """,
                (goal_id, user_id),
            ).fetchone()

            return result is not None

        columns = list(updates.keys())

        query = sql.SQL(
            "UPDATE fitness_goal SET {} WHERE goal_id = %s AND member_id = %s"
        ).format(
            sql.SQL(", ").join(
                sql.SQL("{} = %s").format(sql.Identifier(column)) for column in columns
            )
        )

        values = [updates[column] for column in columns]
        values.extend([goal_id, user_id])

        result = conn.execute(query, values)

    return result.rowcount > 0


# ========================================================================
# SESSION HELPER FUNCTIONS
# ========================================================================


# Gets all class registrations for a given user
def get_taking(user_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM books
            WHERE member_id = %s
            ORDER BY session_id
            """,
            (user_id,),
        ).fetchall()


# Gets all upcoming classes for a given user
def get_upcoming_classes(user_id):
    current_time = datetime.now()

    with get_connection() as conn:
        return conn.execute(
            """
            SELECT s.*
            FROM session s
            JOIN books b ON b.session_id = s.session_id
            WHERE b.member_id = %s
              AND s.start_time > %s
              AND s.status = 'scheduled'
            ORDER BY s.start_time
            """,
            (user_id, current_time),
        ).fetchall()


# Gets all past classes for a given user
def get_past_classes(user_id):
    current_time = datetime.now()

    with get_connection() as conn:
        return conn.execute(
            """
            SELECT s.*
            FROM session s
            JOIN books b ON b.session_id = s.session_id
            WHERE b.member_id = %s
              AND s.end_time < %s
            ORDER BY s.start_time
            """,
            (user_id, current_time),
        ).fetchall()


# Gets available upcoming group fitness classes
def get_available_group_fitness_classes(user_id):
    current_time = datetime.now()

    with get_connection() as conn:
        return conn.execute(
            """
            SELECT s.*
            FROM session s
            WHERE s.session_type = 'group'
              AND s.status = 'scheduled'
              AND s.start_time > %s
              AND NOT EXISTS (
                  SELECT 1
                  FROM books b
                  WHERE b.member_id = %s
                    AND b.session_id = s.session_id
              )
              AND (
                  SELECT COUNT(*)
                  FROM books b
                  WHERE b.session_id = s.session_id
              ) < s.capacity
            ORDER BY s.start_time
            """,
            (current_time, user_id),
        ).fetchall()


# Checks whether a member is already registered for a class
def is_member_registered(user_id, class_id):
    with get_connection() as conn:
        result = conn.execute(
            """
            SELECT 1
            FROM books
            WHERE member_id = %s AND session_id = %s
            """,
            (user_id, class_id),
        ).fetchone()

    return result is not None


# Checks whether a class conflicts with the member's schedule
def has_schedule_conflict(user_id, class_id):
    with get_connection() as conn:
        selected_class = conn.execute(
            """
            SELECT start_time, end_time
            FROM session
            WHERE session_id = %s
            """,
            (class_id,),
        ).fetchone()

        if selected_class is None:
            return False

        result = conn.execute(
            """
            SELECT 1
            FROM books b
            JOIN session s ON s.session_id = b.session_id
            WHERE b.member_id = %s
              AND s.session_id <> %s
              AND s.status = 'scheduled'
              AND tsrange(s.start_time, s.end_time)
                  && tsrange(%s, %s)
            LIMIT 1
            """,
            (
                user_id,
                class_id,
                selected_class["start_time"],
                selected_class["end_time"],
            ),
        ).fetchone()

    return result is not None


# Checks whether a class has reached its registration capacity
def is_class_full(class_id):
    with get_connection() as conn:
        selected_class = conn.execute(
            """
            SELECT capacity
            FROM session
            WHERE session_id = %s
            """,
            (class_id,),
        ).fetchone()

        if selected_class is None:
            return True

        result = conn.execute(
            """
            SELECT COUNT(*) AS registration_count
            FROM books
            WHERE session_id = %s
            """,
            (class_id,),
        ).fetchone()

    return result["registration_count"] >= selected_class["capacity"]


# Registers a member for a class
def register_member_for_class(user_id, class_id):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO books (member_id, session_id)
            VALUES (%s, %s)
            """,
            (user_id, class_id),
        )

    return True


# Cancels a user's booking for a class
def cancel_booking(user_id, class_id):
    with get_connection() as conn:
        result = conn.execute(
            """
            DELETE FROM books
            WHERE member_id = %s AND session_id = %s
            """,
            (user_id, class_id),
        )

    return result.rowcount > 0


# Filters provided booking slots down to ones where trainer is available
def get_available_trainer_slots(trainer_id, booking_slots, exclude_class_id=None):
    available_slots = []

    with get_connection() as conn:
        for slot in booking_slots:
            result = conn.execute(
                """
                SELECT 1
                FROM session
                WHERE trainer_id = %s
                  AND status = 'scheduled'
                  AND (%s::INTEGER IS NULL OR session_id <> %s)
                  AND tsrange(start_time, end_time)
                      && tsrange(%s, %s)
                LIMIT 1
                """,
                (
                    trainer_id,
                    exclude_class_id,
                    exclude_class_id,
                    slot["start_time"],
                    slot["end_time"],
                ),
            ).fetchone()

            if result is None:
                available_slots.append(slot)

    return available_slots


# Finds an available room for a given time slot
def get_available_room(start_time, end_time, exclude_class_id=None):
    with get_connection() as conn:
        result = conn.execute(
            """
            SELECT r.room_id
            FROM room r
            WHERE NOT EXISTS (
                SELECT 1
                FROM session s
                WHERE s.room_id = r.room_id
                  AND s.status = 'scheduled'
                  AND (%s::INTEGER IS NULL OR s.session_id <> %s)
                  AND tsrange(s.start_time, s.end_time)
                      && tsrange(%s, %s)
            )
            ORDER BY r.room_id
            LIMIT 1
            """,
            (
                exclude_class_id,
                exclude_class_id,
                start_time,
                end_time,
            ),
        ).fetchone()

    return result["room_id"] if result else None


def insert_group_fitness_class(
    name, trainer_id, start_time, end_time, room_id, capacity, admin_id
):
    with get_connection() as conn:
        selected_room = conn.execute(
            """
            SELECT capacity
            FROM room
            WHERE room_id = %s
            """,
            (room_id,),
        ).fetchone()

        if selected_room is None or capacity > selected_room["capacity"]:
            return False

        conn.execute(
            """
            INSERT INTO session (
                trainer_id, room_id, created_by_admin_id,
                name, session_type, start_time, end_time,
                capacity, status
            )
            VALUES (%s, %s, %s, %s, 'group', %s, %s, %s, 'scheduled')
            """,
            (
                trainer_id,
                room_id,
                admin_id,
                name,
                start_time,
                end_time,
                capacity,
            ),
        )

    return True


# Takes personal training booking data and inserts into Sessions table
def insert_personal_training_session(
    user_id, trainer_id, trainer_name, start_time, end_time, room_id
):
    with get_connection() as conn:
        result = conn.execute(
            """
            INSERT INTO session (
                trainer_id, room_id, created_by_admin_id,
                name, session_type, start_time, end_time,
                capacity, status
            )
            VALUES (%s, %s, NULL, NULL, 'personal', %s, %s, 1, 'scheduled')
            RETURNING session_id
            """,
            (trainer_id, room_id, start_time, end_time),
        ).fetchone()

        # Associate the member with the session
        conn.execute(
            """
            INSERT INTO books (member_id, session_id)
            VALUES (%s, %s)
            """,
            (user_id, result["session_id"]),
        )

    return True


# Updates an existing personal training session
def update_personal_training_session(
    class_id, trainer_id, trainer_name, start_time, end_time, room_id
):
    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE session
            SET trainer_id = %s,
                start_time = %s,
                end_time = %s,
                room_id = %s
            WHERE session_id = %s
              AND session_type = 'personal'
            """,
            (trainer_id, start_time, end_time, room_id, class_id),
        )

    return result.rowcount > 0


# Returns all upcoming sessions for a specific trainer
def get_upcoming_trainer_sessions(trainer_id):
    current_time = datetime.now()

    with get_connection() as conn:
        return conn.execute(
            """
            SELECT *
            FROM trainer_schedule
            WHERE trainer_id = %s
              AND status = 'scheduled'
              AND start_time >= %s
            ORDER BY start_time
            """,
            (trainer_id, current_time),
        ).fetchall()


# Returns all members registered for a class
def get_class_members(class_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT u.*
            FROM app_user u
            JOIN books b ON b.member_id = u.user_id
            WHERE b.session_id = %s
            ORDER BY u.user_id
            """,
            (class_id,),
        ).fetchall()


# Checks whether a trainer is available for a given time slot
def is_trainer_available(
    trainer_id, start_datetime, end_datetime, exclude_class_id=None
):
    class_date = start_datetime.date()
    start_time = start_datetime.time()
    end_time = end_datetime.time()

    day_of_week = (class_date.weekday() + 1) % 7

    with get_connection() as conn:
        has_matching_availability = conn.execute(
            """
            SELECT 1
            FROM trainer_availability
            WHERE trainer_id = %s
              AND (
                  (is_recurring = TRUE AND day_of_week = %s)
                  OR
                  (is_recurring = FALSE AND specific_date = %s)
              )
              AND start_time <= %s
              AND end_time >= %s
            LIMIT 1
            """,
            (
                trainer_id,
                day_of_week,
                class_date,
                start_time,
                end_time,
            ),
        ).fetchone()

        if has_matching_availability is None:
            return False

        conflicting_session = conn.execute(
            """
            SELECT 1
            FROM session
            WHERE trainer_id = %s
              AND status = 'scheduled'
              AND (%s::INTEGER IS NULL OR session_id <> %s)
              AND tsrange(start_time, end_time)
                  && tsrange(%s, %s)
            LIMIT 1
            """,
            (
                trainer_id,
                exclude_class_id,
                exclude_class_id,
                start_datetime,
                end_datetime,
            ),
        ).fetchone()

    return conflicting_session is None


def get_available_rooms(start_time, end_time, exclude_class_id=None):
    with get_connection() as conn:
        results = conn.execute(
            """
            SELECT r.room_id
            FROM room r
            WHERE NOT EXISTS (
                SELECT 1
                FROM session s
                WHERE s.room_id = r.room_id
                  AND s.status = 'scheduled'
                  AND (%s::INTEGER IS NULL OR s.session_id <> %s)
                  AND tsrange(s.start_time, s.end_time)
                      && tsrange(%s, %s)
            )
            ORDER BY r.room_id
            """,
            (
                exclude_class_id,
                exclude_class_id,
                start_time,
                end_time,
            ),
        ).fetchall()

    return [room["room_id"] for room in results]


def get_all_classes():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM session ORDER BY session_id").fetchall()


def update_group_fitness_class(class_id, trainer_id, start_time, end_time, room_id):
    with get_connection() as conn:
        selected_room = conn.execute(
            """
            SELECT capacity
            FROM room
            WHERE room_id = %s
            """,
            (room_id,),
        ).fetchone()

        if selected_room is None:
            return False

        result = conn.execute(
            """
            UPDATE session
            SET trainer_id = %s,
                start_time = %s,
                end_time = %s,
                room_id = %s,
                capacity = %s
            WHERE session_id = %s
              AND session_type = 'group'
            """,
            (
                trainer_id,
                start_time,
                end_time,
                room_id,
                selected_room["capacity"],
                class_id,
            ),
        )

    return result.rowcount > 0


# Returns the trainer associated with a class
def get_class_trainer(class_id):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT u.*
            FROM app_user u
            JOIN trainer t ON t.user_id = u.user_id
            JOIN session s ON s.trainer_id = t.user_id
            WHERE s.session_id = %s
            """,
            (class_id,),
        ).fetchone()


# ========================================================================
# MAINTENANCE/EQUIPMENT HELPER FUNCTIONS
# ========================================================================


# Returns all equipment
def get_all_equipment():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM equipment ORDER BY equipment_id").fetchall()


# Inserts a new maintenance issue
def insert_maintenance_issue(equipment_id, room_id, assigned_admin_id, description):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO maintenance_issue (
                equipment_id, room_id, assigned_admin_id, description
            )
            VALUES (%s, %s, %s, %s)
            """,
            (equipment_id, room_id, assigned_admin_id, description),
        )

    return True


# Returns all maintenance issues
def get_all_maintenance_issues():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM maintenance_issue ORDER BY issue_id"
        ).fetchall()


# Returns equipment by ID
def get_equipment(equipment_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM equipment WHERE equipment_id = %s",
            (equipment_id,),
        ).fetchone()


# Returns all rooms
def get_all_rooms():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM room ORDER BY room_id").fetchall()


def get_room(room_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM room WHERE room_id = %s",
            (room_id,),
        ).fetchone()


# Updates the status of a maintenance issue
def update_maintenance_issue(issue_id, status):
    valid_statuses = ["open", "in_progress", "resolved"]

    if status not in valid_statuses:
        return False

    resolved_at = datetime.now() if status == "resolved" else None

    with get_connection() as conn:
        result = conn.execute(
            """
            UPDATE maintenance_issue
            SET status = %s,
                resolved_at = %s
            WHERE issue_id = %s
            """,
            (status, resolved_at, issue_id),
        )

    return result.rowcount > 0
