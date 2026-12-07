from datetime import date, datetime, time

# Next IDs are for mocking autoincrement
next_user_id = 6
next_goal_id = 7
next_metric_id = 7
next_class_id = 10
next_availability_id = 7
next_issue_id = 1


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
    {"user_id": 1, "date_of_birth": date(2002, 5, 15)},
    {"user_id": 2, "date_of_birth": date(2001, 9, 22)},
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
        "recorded_at": datetime(2026, 11, 20, 9, 30),
    },
    {
        "metric_id": 2,
        "user_id": 1,
        "weight": 77.8,
        "heart_rate": 70,
        "body_fat_pct": 18.9,
        "height_cm": 178,
        "recorded_at": datetime(2026, 11, 27, 10, 15),
    },
    {
        "metric_id": 3,
        "user_id": 1,
        "weight": 77.2,
        "heart_rate": 68,
        "body_fat_pct": 18.5,
        "height_cm": 178,
        "recorded_at": datetime(2026, 12, 4, 8, 45),
    },
    {
        "metric_id": 4,
        "user_id": 2,
        "weight": 65.2,
        "heart_rate": 76,
        "body_fat_pct": 25.1,
        "height_cm": 165,
        "recorded_at": datetime(2026, 11, 21, 11, 0),
    },
    {
        "metric_id": 5,
        "user_id": 2,
        "weight": 64.8,
        "heart_rate": 74,
        "body_fat_pct": 24.8,
        "height_cm": 165,
        "recorded_at": datetime(2026, 11, 28, 11, 30),
    },
    {
        "metric_id": 6,
        "user_id": 2,
        "weight": 64.5,
        "heart_rate": 73,
        "body_fat_pct": 24.5,
        "height_cm": 165,
        "recorded_at": datetime(2026, 12, 4, 9, 0),
    },
]

goals = [
    {
        "goal_id": 1,
        "user_id": 1,
        "goal_type": "weight",
        "target_value": 75.0,
        "created_at": datetime(2026, 11, 15, 10, 0),
        "status": "active",
    },
    {
        "goal_id": 2,
        "user_id": 1,
        "goal_type": "heart_rate",
        "target_value": 65,
        "created_at": datetime(2026, 10, 20, 14, 30),
        "status": "active",
    },
    {
        "goal_id": 3,
        "user_id": 1,
        "goal_type": "weight",
        "target_value": 80.0,
        "created_at": datetime(2026, 9, 10, 11, 0),
        "status": "completed",
    },
    {
        "goal_id": 4,
        "user_id": 2,
        "goal_type": "weight",
        "target_value": 70.0,
        "created_at": datetime(2026, 11, 25, 9, 15),
        "status": "active",
    },
    {
        "goal_id": 5,
        "user_id": 2,
        "goal_type": "heart_rate",
        "target_value": 68,
        "created_at": datetime(2026, 11, 1, 13, 0),
        "status": "active",
    },
    {
        "goal_id": 6,
        "user_id": 2,
        "goal_type": "weight",
        "target_value": 65.0,
        "created_at": datetime(2026, 8, 15, 16, 30),
        "status": "completed",
    },
]


# ========================================================================
# CLASSES TABLES
# ========================================================================


classes = [
    {
        "class_id": 1,
        "name": "Training with Alex Brown",
        "session_type": "personal training",
        "status": "completed",
        "capacity": 1,
        "room_id": 104,
        "start_time": datetime(2026, 11, 20, 10, 0),
        "end_time": datetime(2026, 11, 20, 11, 0),
    },
    {
        "class_id": 2,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "completed",
        "capacity": 20,
        "room_id": 108,
        "start_time": datetime(2026, 11, 25, 14, 0),
        "end_time": datetime(2026, 11, 25, 15, 0),
    },
    {
        "class_id": 3,
        "name": "Training with Alex Brown",
        "session_type": "personal training",
        "status": "scheduled",
        "capacity": 1,
        "room_id": 102,
        "start_time": datetime(2026, 12, 8, 10, 0),
        "end_time": datetime(2026, 12, 8, 11, 0),
    },
    {
        "class_id": 4,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 108,
        "start_time": datetime(2026, 12, 8, 12, 0),
        "end_time": datetime(2026, 12, 8, 13, 0),
    },
    {
        "class_id": 5,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "completed",
        "capacity": 20,
        "room_id": 106,
        "start_time": datetime(2026, 11, 28, 9, 0),
        "end_time": datetime(2026, 11, 28, 10, 0),
    },
    {
        "class_id": 6,
        "name": "Training with Emily Jones",
        "session_type": "personal training",
        "status": "scheduled",
        "capacity": 1,
        "room_id": 105,
        "start_time": datetime(2026, 12, 10, 13, 0),
        "end_time": datetime(2026, 12, 10, 14, 0),
    },
    {
        "class_id": 7,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 107,
        "start_time": datetime(2026, 12, 7, 9, 0),
        "end_time": datetime(2026, 12, 7, 10, 0),
    },
    {
        "class_id": 8,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 109,
        "start_time": datetime(2026, 12, 9, 13, 0),
        "end_time": datetime(2026, 12, 9, 14, 0),
    },
    {
        "class_id": 9,
        "name": "Group Fitness",
        "session_type": "group fitness",
        "status": "scheduled",
        "capacity": 20,
        "room_id": 110,
        "start_time": datetime(2026, 12, 8, 12, 30),
        "end_time": datetime(2026, 12, 8, 13, 30),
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


# Relationship between trainers and classes Maps trainers to the classes they lead
leads = [
    {"trainer_id": 3, "class_id": 1},
    {"trainer_id": 3, "class_id": 2},
    {"trainer_id": 3, "class_id": 3},
    {"trainer_id": 4, "class_id": 4},
    {"trainer_id": 4, "class_id": 5},
    {"trainer_id": 4, "class_id": 6},
    {"trainer_id": 3, "class_id": 7},
    {"trainer_id": 3, "class_id": 8},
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
        "start_time": time(9, 0),
        "end_time": time(12, 0),
    },
    {
        "availability_id": 2,
        "trainer_id": 3,
        "is_recurring": True,
        "day_of_week": 3,  # Wednesday
        "specific_date": None,
        "start_time": time(13, 0),
        "end_time": time(17, 0),
    },
    {
        "availability_id": 3,
        "trainer_id": 3,
        "is_recurring": False,
        "day_of_week": None,
        "specific_date": date(2026, 12, 8),
        "start_time": time(11, 0),
        "end_time": time(14, 0),
    },
    # Emily (Trainer ID: 4)
    {
        "availability_id": 4,
        "trainer_id": 4,
        "is_recurring": True,
        "day_of_week": 2,  # Tuesday
        "specific_date": None,
        "start_time": time(10, 0),
        "end_time": time(14, 0),
    },
    {
        "availability_id": 5,
        "trainer_id": 4,
        "is_recurring": True,
        "day_of_week": 4,  # Thursday
        "specific_date": None,
        "start_time": time(13, 0),
        "end_time": time(17, 0),
    },
    {
        "availability_id": 6,
        "trainer_id": 4,
        "is_recurring": False,
        "day_of_week": None,
        "specific_date": date(2026, 12, 12),
        "start_time": time(9, 0),
        "end_time": time(12, 0),
    },
]


# ========================================================================
# EQUIPMENT TABLE
# ========================================================================


equipment = [
    {
        "equipment_id": 1,
        "name": "Treadmill",
        "status": "operational",
    },
    {
        "equipment_id": 2,
        "name": "Exercise Bike",
        "status": "operational",
    },
    {
        "equipment_id": 3,
        "name": "Bench Press",
        "status": "needs_repair",
    },
    {
        "equipment_id": 4,
        "name": "Leg Press Machine",
        "status": "operational",
    },
    {
        "equipment_id": 5,
        "name": "Rowing Machine",
        "status": "operational",
    },
]


# ========================================================================
# MAINTENANCE ISSUE TABLE
# ========================================================================


maintenance_issues = []


# ========================================================================
# ROOMS TABLE
# ========================================================================


rooms = [
    {"room_id": 101},
    {"room_id": 102},
    {"room_id": 103},
    {"room_id": 104},
    {"room_id": 105},
    {"room_id": 106},
    {"room_id": 107},
    {"room_id": 108},
    {"room_id": 109},
    {"room_id": 110},
]
