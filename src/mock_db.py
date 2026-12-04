# Next IDs are for mocking autoincrement
next_user_id = 6
next_goal_id = 7
next_metric_id = 7
next_class_id = 7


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

members = [{"user_id": 1}, {"user_id": 2}]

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
        "recorded_at": "2026-11-20 09:30:00",
    },
    {
        "metric_id": 2,
        "user_id": 1,
        "weight": 77.8,
        "heart_rate": 70,
        "recorded_at": "2026-11-27 10:15:00",
    },
    {
        "metric_id": 3,
        "user_id": 1,
        "weight": 77.2,
        "heart_rate": 68,
        "recorded_at": "2026-12-04 08:45:00",
    },
    {
        "metric_id": 4,
        "user_id": 2,
        "weight": 65.2,
        "heart_rate": 76,
        "recorded_at": "2026-11-21 11:00:00",
    },
    {
        "metric_id": 5,
        "user_id": 2,
        "weight": 64.8,
        "heart_rate": 74,
        "recorded_at": "2026-11-28 11:30:00",
    },
    {
        "metric_id": 6,
        "user_id": 2,
        "weight": 64.5,
        "heart_rate": 73,
        "recorded_at": "2026-12-04 09:00:00",
    },
]

goals = [
    # Member 1
    {
        "goal_id": 1,
        "user_id": 1,
        "metric_type": "weight",
        "goal_type": "decrease",
        "target_value": 75.0,
        "created_at": "2026-11-15 10:00:00",
        "status": "active",
    },
    {
        "goal_id": 2,
        "user_id": 1,
        "metric_type": "heart_rate",
        "goal_type": "decrease",
        "target_value": 65,
        "created_at": "2026-10-20 14:30:00",
        "status": "active",
    },
    {
        "goal_id": 3,
        "user_id": 1,
        "metric_type": "weight",
        "goal_type": "increase",
        "target_value": 80.0,
        "created_at": "2026-09-10 11:00:00",
        "status": "completed",
    },
    # Member 2
    {
        "goal_id": 4,
        "user_id": 2,
        "metric_type": "weight",
        "goal_type": "increase",
        "target_value": 70.0,
        "created_at": "2026-11-25 09:15:00",
        "status": "active",
    },
    {
        "goal_id": 5,
        "user_id": 2,
        "metric_type": "heart_rate",
        "goal_type": "decrease",
        "target_value": 68,
        "created_at": "2026-11-01 13:00:00",
        "status": "active",
    },
    {
        "goal_id": 6,
        "user_id": 2,
        "metric_type": "weight",
        "goal_type": "decrease",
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
        "type": "personal training",
        "scheduled_at": "2026-11-20 10:00:00"
    },
    {
        "class_id": 2,
        "type": "group fitness",
        "scheduled_at": "2026-11-25 14:00:00"
    },
    {
        "class_id": 3,
        "type": "personal training",
        "scheduled_at": "2026-12-06 11:00:00"
    },
    {
        "class_id": 4,
        "type": "group fitness",
        "scheduled_at": "2026-12-08 15:00:00"
    },
    {
        "class_id": 5,
        "type": "group fitness",
        "scheduled_at": "2026-11-28 09:00:00"
    },
    {
        "class_id": 6,
        "type": "personal training",
        "scheduled_at": "2026-12-10 13:00:00"
    }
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
    {"user_id": 2, "class_id": 6}
]
