next_id = 6  # For auto increment

users = [
    {
        "user_id": 1,
        "username": "john",
        "password": "john123",
        "first_name": "John",
        "last_name": "Smith",
    },
    {
        "user_id": 2,
        "username": "sarah",
        "password": "sarah123",
        "first_name": "Sarah",
        "last_name": "Johnson",
    },
    {
        "user_id": 3,
        "username": "alex",
        "password": "alex123",
        "first_name": "Alex",
        "last_name": "Brown",
    },
    {
        "user_id": 4,
        "username": "emily",
        "password": "emily123",
        "first_name": "Emily",
        "last_name": "Davis",
    },
    {
        "user_id": 5,
        "username": "admin",
        "password": "admin123",
        "first_name": "Admin",
        "last_name": "User",
    },
]

members = [{"user_id": 1}, {"user_id": 2}]

trainers = [{"user_id": 3}, {"user_id": 4}]

admins = [{"user_id": 5}]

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
