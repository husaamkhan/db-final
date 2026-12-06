# Next IDs are for mocking autoincrement
next_user_id = 6
next_goal_id = 7
next_metric_id = 7
next_class_id = 11


# ========================================================================
# USER TABLES
# ========================================================================


users = [
    {
        "user_id": 1,
        "username": "john",
        "password": "password123",
        "first_name": "John",
        "last_name": "Doe",
        "email": "john@example.com",
    },
    {
        "user_id": 2,
        "username": "sarah",
        "password": "password123",
        "first_name": "Sarah",
        "last_name": "Smith",
        "email": "sarah@example.com",
    },
    {
        "user_id": 3,
        "username": "alex",
        "password": "password123",
        "first_name": "Alex",
        "last_name": "Brown",
        "email": "alex@example.com",
    },
    {
        "user_id": 4,
        "username": "emily",
        "password": "password123",
        "first_name": "Emily",
        "last_name": "Jones",
        "email": "emily@example.com",
    },
    {
        "user_id": 5,
        "username": "admin",
        "password": "password123",
        "first_name": "Admin",
        "last_name": "User",
        "email": "admin@example.com",
    },
]

members = [
    {"user_id": 1, "date_of_birth": "2002-05-15"},
    {"user_id": 2, "date_of_birth": "2001-09-22"},
]

trainers = [{"user_id": 3}, {"user_id": 4}]

admins = [{"user_id": 5}]


# ========================================================================
# METRICS AND GOALS TABLES
# ========================================================================


health_metrics = [
    {
        "metric_id": 1,
        "user_id": 1,
        "weight": 78.5,
        "heart_rate": 72,
        "body_fat_pct": 19.2,
        "height_cm": 178,
        "recorded_at": "2026-11-20 09:30:00",
    },
    {
        "metric_id": 2,
        "user_id": 1,
        "weight": 77.8,
        "heart_rate": 70,
        "body_fat_pct": 18.9,
        "height_cm": 178,
        "recorded_at": "2026-11-27 10:15:00",
    },
    {
        "metric_id": 3,
        "user_id": 1,
        "weight": 77.2,
        "heart_rate": 68,
        "body_fat_pct": 18.5,
        "height_cm": 178,
        "recorded_at": "2026-12-04 08:45:00",
    },
    {
        "metric_id": 4,
        "user_id": 2,
        "weight": 65.2,
        "heart_rate": 76,
        "body_fat_pct": 25.1,
        "height_cm": 165,
        "recorded_at": "2026-11-21 11:00:00",
    },
    {
        "metric_id": 5,
        "user_id": 2,
        "weight": 64.8,
        "heart_rate": 74,
        "body_fat_pct": 24.8,
        "height_cm": 165,
        "recorded_at": "2026-11-28 11:30:00",
    },
    {
        "metric_id": 6,
        "user_id": 2,
        "weight": 64.5,
        "heart_rate": 73,
        "body_fat_pct": 24.5,
        "height_cm": 165,
        "recorded_at": "2026-12-04 09:00:00",
    },
]

goals = [
    {
        "goal_id": 1,
        "user_id": 1,
        "goal_type": "weight",
        "target_value": 75.0,
        "created_at": "2026-11-15 10:00:00",
        "status": "active",
    },
    {
        "goal_id": 2,
        "user_id": 1,
        "goal_type": "heart_rate",
        "target_value": 65,
        "created_at": "2026-10-20 14:30:00",
        "status": "active",
    },
    {
        "goal_id": 3,
        "user_id": 1,
        "goal_type": "weight",
        "target_value": 80.0,
        "created_at": "2026-09-10 11:00:00",
        "status": "completed",
    },
    {
        "goal_id": 4,
        "user_id": 2,
        "goal_type": "weight",
        "target_value": 70.0,
        "created_at": "2026-11-25 09:15:00",
        "status": "active",
    },
    {
        "goal_id": 5,
        "user_id": 2,
        "goal_type": "heart_rate",
        "target_value": 68,
        "created_at": "2026-11-01 13:00:00",
        "status": "active",
    },
    {
        "goal_id": 6,
        "user_id": 2,
        "goal_type": "weight",
        "target_value": 65.0,
        "created_at": "2026-08-15 16:30:00",
        "status": "completed",
    },
]

# ========================================================================
# CLASSES TABLES
# ========================================================================


classes = [
    {
        "class_id": 1,
        "name": "Personal Training",
        "session_type": "personal training",
        "status": "completed",
        "capacity": 1,
        "room_id": 104,
        "start_time": "2026-11-20 10:00:00",
        "end_time": "2026-11-20 11:00:00",
    },
    {
        "class_id": 2,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "completed",
        "capacity": 20,
        "room_id": 108,
        "start_time": "2026-11-25 14:00:00",
        "end_time": "2026-11-25 15:00:00",
    },
    {
        "class_id": 3,
        "name": "Personal Training",
        "session_type": "personal training",
        "status": "scheduled",
        "capacity": 1,
        "room_id": 102,
        "start_time": "2026-12-06 11:00:00",
        "end_time": "2026-12-06 12:00:00",
    },
    {
        "class_id": 4,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 108,
        "start_time": "2026-12-08 15:00:00",
        "end_time": "2026-12-08 16:00:00",
    },
    {
        "class_id": 5,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "completed",
        "capacity": 20,
        "room_id": 106,
        "start_time": "2026-11-28 09:00:00",
        "end_time": "2026-11-28 10:00:00",
    },
    {
        "class_id": 6,
        "name": "Personal Training",
        "session_type": "personal training",
        "status": "scheduled",
        "capacity": 1,
        "room_id": 105,
        "start_time": "2026-12-10 13:00:00",
        "end_time": "2026-12-10 14:00:00",
    },
    {
        "class_id": 7,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 107,
        "start_time": "2026-12-07 09:00:00",
        "end_time": "2026-12-07 10:00:00",
    },
    {
        "class_id": 8,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 109,
        "start_time": "2026-12-09 17:00:00",
        "end_time": "2026-12-09 18:00:00",
    },
    {
        "class_id": 9,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 106,
        "start_time": "2026-12-11 12:00:00",
        "end_time": "2026-12-11 13:00:00",
    },
    {
        "class_id": 10,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 2,
        "room_id": 110,
        "start_time": "2026-12-13 14:00:00",
        "end_time": "2026-12-13 15:00:00",
    },
]

# Relationship between users and classes
# Maps classes to the users taking them or who have taken them
taking = [
    {"user_id": 1, "class_id": 1},
    {"user_id": 1, "class_id": 2},
    {"user_id": 1, "class_id": 3},
    {"user_id": 1, "class_id": 4},
    {"user_id": 2, "class_id": 2},
    {"user_id": 2, "class_id": 5},
    {"user_id": 2, "class_id": 6},
]


# ========================================================================
# TRAINER AVAILABILITIES
# ========================================================================


trainer_availabilities = [
    # Alex (Trainer ID: 3)
    {
        "availability_id": 1,
        "trainer_id": 3,
        "is_recurring": True,
        "day_of_week": 1,  # Monday
        "specific_date": None,
        "start_time": "09:00:00",
        "end_time": "12:00:00",
    },
    {
        "availability_id": 2,
        "trainer_id": 3,
        "is_recurring": True,
        "day_of_week": 3,  # Wednesday
        "specific_date": None,
        "start_time": "13:00:00",
        "end_time": "17:00:00",
    },
    {
        "availability_id": 3,
        "trainer_id": 3,
        "is_recurring": False,
        "day_of_week": None,
        "specific_date": "2026-12-08",
        "start_time": "09:00:00",
        "end_time": "12:00:00",
    },
    # Emily (Trainer ID: 4)
    {
        "availability_id": 4,
        "trainer_id": 4,
        "is_recurring": True,
        "day_of_week": 2,  # Tuesday
        "specific_date": None,
        "start_time": "10:00:00",
        "end_time": "14:00:00",
    },
    {
        "availability_id": 5,
        "trainer_id": 4,
        "is_recurring": True,
        "day_of_week": 4,  # Thursday
        "specific_date": None,
        "start_time": "13:00:00",
        "end_time": "17:00:00",
    },
    {
        "availability_id": 6,
        "trainer_id": 4,
        "is_recurring": False,
        "day_of_week": None,
        "specific_date": "2026-12-12",
        "start_time": "09:00:00",
        "end_time": "12:00:00",
    },
]
