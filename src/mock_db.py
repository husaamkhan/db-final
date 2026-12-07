from datetime import date, datetime, time

# Next IDs for mocking autoincrement
next_user_id = 6
next_goal_id = 7
next_metric_id = 7
next_session_id = 10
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

trainers = [
    {"user_id": 3},
    {"user_id": 4},
]

admins = [
    {"user_id": 5},
]


# ========================================================================
# HEALTH METRIC TABLE
# ========================================================================


health_metrics = [
    {
        "metric_id": 1,
        "member_id": 1,
        "weight_kg": 78.5,
        "heart_rate": 72,
        "body_fat_pct": 19.2,
        "height_cm": 178,
        "recorded_at": datetime(2026, 11, 20, 9, 30),
    },
    {
        "metric_id": 2,
        "member_id": 1,
        "weight_kg": 77.8,
        "heart_rate": 70,
        "body_fat_pct": 18.9,
        "height_cm": 178,
        "recorded_at": datetime(2026, 11, 27, 10, 15),
    },
    {
        "metric_id": 3,
        "member_id": 1,
        "weight_kg": 77.2,
        "heart_rate": 68,
        "body_fat_pct": 18.5,
        "height_cm": 178,
        "recorded_at": datetime(2026, 12, 4, 8, 45),
    },
    {
        "metric_id": 4,
        "member_id": 2,
        "weight_kg": 65.2,
        "heart_rate": 76,
        "body_fat_pct": 25.1,
        "height_cm": 165,
        "recorded_at": datetime(2026, 11, 21, 11, 0),
    },
    {
        "metric_id": 5,
        "member_id": 2,
        "weight_kg": 64.8,
        "heart_rate": 74,
        "body_fat_pct": 24.8,
        "height_cm": 165,
        "recorded_at": datetime(2026, 11, 28, 11, 30),
    },
    {
        "metric_id": 6,
        "member_id": 2,
        "weight_kg": 64.5,
        "heart_rate": 73,
        "body_fat_pct": 24.5,
        "height_cm": 165,
        "recorded_at": datetime(2026, 12, 4, 9, 0),
    },
]


# ========================================================================
# FITNESS GOAL TABLE
# ========================================================================


goals = [
    {
        "goal_id": 1,
        "member_id": 1,
        "goal_type": "weight",
        "target_value": 75.0,
        "status": "active",
    },
    {
        "goal_id": 2,
        "member_id": 1,
        "goal_type": "heart_rate",
        "target_value": 65,
        "status": "active",
    },
    {
        "goal_id": 3,
        "member_id": 1,
        "goal_type": "weight",
        "target_value": 80.0,
        "status": "achieved",
    },
    {
        "goal_id": 4,
        "member_id": 2,
        "goal_type": "weight",
        "target_value": 70.0,
        "status": "active",
    },
    {
        "goal_id": 5,
        "member_id": 2,
        "goal_type": "heart_rate",
        "target_value": 68,
        "status": "active",
    },
    {
        "goal_id": 6,
        "member_id": 2,
        "goal_type": "weight",
        "target_value": 65.0,
        "status": "achieved",
    },
]


# ========================================================================
# ROOM TABLE
# ========================================================================


rooms = [
    {"room_id": 101, "name": "Studio 1", "capacity": 5},
    {"room_id": 102, "name": "Studio 2", "capacity": 5},
    {"room_id": 103, "name": "Studio 3", "capacity": 5},
    {"room_id": 104, "name": "Training Room 1", "capacity": 5},
    {"room_id": 105, "name": "Training Room 2", "capacity": 5},
    {"room_id": 106, "name": "Studio 4", "capacity": 5},
    {"room_id": 107, "name": "Studio 5", "capacity": 5},
    {"room_id": 108, "name": "Studio 6", "capacity": 5},
    {"room_id": 109, "name": "Studio 7", "capacity": 5},
    {"room_id": 110, "name": "Studio 8", "capacity": 5},
]


# ========================================================================
# SESSION TABLE
# ========================================================================


sessions = [
    {
        "session_id": 1,
        "trainer_id": 3,
        "room_id": 104,
        "created_by_admin_id": None,
        "name": None,
        "session_type": "personal",
        "status": "completed",
        "capacity": 1,
        "start_time": datetime(2026, 11, 20, 10, 0),
        "end_time": datetime(2026, 11, 20, 11, 0),
    },
    {
        "session_id": 2,
        "trainer_id": 3,
        "room_id": 108,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "completed",
        "capacity": 5,
        "start_time": datetime(2026, 11, 25, 14, 0),
        "end_time": datetime(2026, 11, 25, 15, 0),
    },
    {
        "session_id": 3,
        "trainer_id": 3,
        "room_id": 102,
        "created_by_admin_id": None,
        "name": None,
        "session_type": "personal",
        "status": "scheduled",
        "capacity": 1,
        "start_time": datetime(2026, 12, 8, 10, 0),
        "end_time": datetime(2026, 12, 8, 11, 0),
    },
    {
        "session_id": 4,
        "trainer_id": 4,
        "room_id": 108,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "scheduled",
        "capacity": 5,
        "start_time": datetime(2026, 12, 8, 12, 0),
        "end_time": datetime(2026, 12, 8, 13, 0),
    },
    {
        "session_id": 5,
        "trainer_id": 4,
        "room_id": 106,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "completed",
        "capacity": 5,
        "start_time": datetime(2026, 11, 28, 9, 0),
        "end_time": datetime(2026, 11, 28, 10, 0),
    },
    {
        "session_id": 6,
        "trainer_id": 4,
        "room_id": 105,
        "created_by_admin_id": None,
        "name": None,
        "session_type": "personal",
        "status": "scheduled",
        "capacity": 1,
        "start_time": datetime(2026, 12, 10, 13, 0),
        "end_time": datetime(2026, 12, 10, 14, 0),
    },
    {
        "session_id": 7,
        "trainer_id": 3,
        "room_id": 107,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "scheduled",
        "capacity": 5,
        "start_time": datetime(2026, 12, 7, 9, 0),
        "end_time": datetime(2026, 12, 7, 10, 0),
    },
    {
        "session_id": 8,
        "trainer_id": 3,
        "room_id": 109,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "scheduled",
        "capacity": 5,
        "start_time": datetime(2026, 12, 9, 13, 0),
        "end_time": datetime(2026, 12, 9, 14, 0),
    },
    {
        "session_id": 9,
        "trainer_id": 3,
        "room_id": 110,
        "created_by_admin_id": 5,
        "name": "Group Fitness",
        "session_type": "group",
        "status": "scheduled",
        "capacity": 5,
        "start_time": datetime(2026, 12, 8, 12, 30),
        "end_time": datetime(2026, 12, 8, 13, 30),
    },
]


# ========================================================================
# BOOKS TABLE
# ========================================================================


books = [
    {"member_id": 1, "session_id": 1},
    {"member_id": 1, "session_id": 2},
    {"member_id": 1, "session_id": 3},
    {"member_id": 1, "session_id": 4},
    {"member_id": 2, "session_id": 2},
    {"member_id": 2, "session_id": 5},
    {"member_id": 2, "session_id": 6},
]


# ========================================================================
# TRAINER AVAILABILITY TABLE
# ========================================================================


trainer_availabilities = [
    # Alex (Trainer ID: 3)
    {
        "availability_id": 1,
        "trainer_id": 3,
        "is_recurring": True,
        "day_of_week": 1,
        "specific_date": None,
        "start_time": time(9, 0),
        "end_time": time(12, 0),
    },
    {
        "availability_id": 2,
        "trainer_id": 3,
        "is_recurring": True,
        "day_of_week": 3,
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
        "day_of_week": 2,
        "specific_date": None,
        "start_time": time(10, 0),
        "end_time": time(14, 0),
    },
    {
        "availability_id": 5,
        "trainer_id": 4,
        "is_recurring": True,
        "day_of_week": 4,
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
