SET ROLE app_user;


-- ========================================================================
-- USERS
-- ========================================================================
-- Members: 1, 2, 6
-- Trainers: 3, 4, 7
-- Admins: 5, 8, 9
-- app_user has 9 rows because each role table needs 3+ distinct people.

INSERT INTO app_user (
    user_id, username, password, email, first_name, last_name
)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 'john',   'password123', 'john@example.com',   'John',  'Doe'),
    (2, 'sarah',  'password123', 'sarah@example.com',  'Sarah', 'Smith'),
    (3, 'alex',   'password123', 'alex@example.com',   'Alex',  'Brown'),
    (4, 'emily',  'password123', 'emily@example.com',  'Emily', 'Jones'),
    (5, 'admin',  'password123', 'admin@example.com',  'Admin', 'User'),
    (6, 'mike',   'password123', 'mike@example.com',   'Mike',  'Wilson'),
    (7, 'lisa',   'password123', 'lisa@example.com',   'Lisa',  'Taylor'),
    (8, 'maria',  'password123', 'maria@example.com',  'Maria', 'Garcia'),
    (9, 'david',  'password123', 'david@example.com',  'David', 'Lee');


INSERT INTO member (user_id, date_of_birth)
VALUES
    (1, '2002-05-15'),
    (2, '2001-09-22'),
    (6, '2000-03-10');


INSERT INTO trainer (user_id)
VALUES (3), (4), (7);


INSERT INTO admin_staff (user_id)
VALUES (5), (8), (9);


-- ========================================================================
-- HEALTH METRICS
-- ========================================================================

INSERT INTO health_metric (
    metric_id, member_id, weight_kg, heart_rate,
    body_fat_pct, height_cm, recorded_at
)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 1, 78.5, 72, 19.2, 178, '2026-11-20 09:30:00'),
    (2, 1, 77.2, 68, 18.5, 178, '2026-12-04 08:45:00'),
    (3, 2, 65.2, 76, 25.1, 165, '2026-11-21 11:00:00'),
    (4, 2, 64.5, 73, 24.5, 165, '2026-12-04 09:00:00'),
    (5, 6, 84.0, 70, 21.0, 182, '2026-12-01 10:00:00');


-- ========================================================================
-- FITNESS GOALS
-- ========================================================================

INSERT INTO fitness_goal (
    goal_id, member_id, goal_type, target_value, status
)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 1, 'weight',     75.0, 'active'),
    (2, 1, 'heart_rate', 65.0, 'active'),
    (3, 2, 'weight',     70.0, 'active'),
    (4, 2, 'weight',     65.0, 'achieved'),
    (5, 6, 'weight',     80.0, 'active');


-- ========================================================================
-- ROOMS
-- ========================================================================

INSERT INTO room (room_id, name, capacity)
OVERRIDING SYSTEM VALUE
VALUES
    (101, 'Studio 1',        5),
    (102, 'Studio 2',        5),
    (103, 'Studio 3',        5),
    (104, 'Training Room 1', 5),
    (105, 'Training Room 2', 5);


-- ========================================================================
-- TRAINER AVAILABILITY
-- ========================================================================
-- day_of_week: 0 = Sunday ... 6 = Saturday

INSERT INTO trainer_availability (
    availability_id, trainer_id, is_recurring,
    day_of_week, specific_date, start_time, end_time
)
OVERRIDING SYSTEM VALUE
VALUES
    -- Alex: every Monday, 9 AM - 12 PM
    (1, 3, TRUE,  1, NULL,         '09:00', '12:00'),

    -- Alex: Tuesday, December 8, 11 AM - 2 PM (one-time)
    (2, 3, FALSE, NULL, '2026-12-08', '11:00', '14:00'),

    -- Emily: every Tuesday, 10 AM - 2 PM
    (3, 4, TRUE,  2, NULL,         '10:00', '14:00'),

    -- Emily: every Thursday, 1 PM - 5 PM
    (4, 4, TRUE,  4, NULL,         '13:00', '17:00'),

    -- Lisa: Saturday, December 12, 9 AM - 12 PM (one-time)
    (5, 7, FALSE, NULL, '2026-12-12', '09:00', '12:00');


-- ========================================================================
-- SESSIONS
-- ========================================================================
-- Every session fits inside the trainer's availability.
-- No trainer or room is double-booked.
-- Session 1 is inserted as 'scheduled' so bookings pass the booking
-- trigger, then it is marked 'completed' after the bookings are added.

INSERT INTO session (
    session_id, trainer_id, room_id, created_by_admin_id,
    name, session_type, start_time, end_time, capacity, status
)
OVERRIDING SYSTEM VALUE
VALUES
    -- Alex: Monday, December 7, 10-11 AM (Training Room 1)
    (1, 3, 104, 5, 'Group Fitness', 'group',
     '2026-12-07 10:00:00', '2026-12-07 11:00:00', 5, 'scheduled'),

    -- Alex: Tuesday, December 8, 11 AM - 12 PM (Studio 2)
    (2, 3, 102, 5, 'Group Fitness', 'group',
     '2026-12-08 11:00:00', '2026-12-08 12:00:00', 5, 'scheduled'),

    -- Emily: Tuesday, December 8, 12-1 PM (Studio 1)
    (3, 4, 101, 8, 'Group Fitness', 'group',
     '2026-12-08 12:00:00', '2026-12-08 13:00:00', 5, 'scheduled'),

    -- Emily: Thursday, December 10, 1-2 PM (Training Room 2)
    (4, 4, 105, 8, 'Group Fitness', 'group',
     '2026-12-10 13:00:00', '2026-12-10 14:00:00', 5, 'scheduled'),

    -- Lisa: Saturday, December 12, 9-10 AM (Studio 3)
    (5, 7, 103, 9, 'Group Fitness', 'group',
     '2026-12-12 09:00:00', '2026-12-12 10:00:00', 5, 'scheduled');


-- ========================================================================
-- BOOKINGS
-- ========================================================================
-- All inserts go through the booking trigger (capacity, status, and
-- member time-conflict checks). Session 2 ends at 12:00 and session 3
-- starts at 12:00, so Sarah's back-to-back bookings do not overlap.

INSERT INTO books (member_id, session_id)
VALUES
    (1, 1),
    (1, 2),
    (2, 2),
    (2, 3),
    (6, 4);

UPDATE session
SET status = 'completed'
WHERE session_id = 1;


-- ========================================================================
-- EQUIPMENT
-- ========================================================================

INSERT INTO equipment (equipment_id, name, status)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 'Treadmill',          'operational'),
    (2, 'Exercise Bike',      'operational'),
    (3, 'Bench Press',        'needs_repair'),
    (4, 'Leg Press Machine',  'under_repair'),
    (5, 'Rowing Machine',     'operational');


-- ========================================================================
-- MAINTENANCE ISSUES
-- ========================================================================
-- Statuses match the equipment above. A resolved issue must have
-- resolved_at set, and an unresolved issue must not.

INSERT INTO maintenance_issue (
    issue_id, equipment_id, room_id, assigned_admin_id,
    description, status, resolved_at
)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 3, NULL, 5,
     'Bench press frame is loose and needs tightening.',
     'open', NULL),

    (2, 4, NULL, 8,
     'Leg press cable is frayed and is being replaced.',
     'in_progress', NULL),

    (3, NULL, 103, 9,
     'Studio 3 ceiling light was flickering. Bulb replaced.',
     'resolved', '2026-12-02 15:00:00');


-- ========================================================================
-- RESET IDENTITY SEQUENCES
-- ========================================================================

SELECT setval(
    pg_get_serial_sequence('app_user', 'user_id'),
    (SELECT MAX(user_id) FROM app_user)
);

SELECT setval(
    pg_get_serial_sequence('health_metric', 'metric_id'),
    (SELECT MAX(metric_id) FROM health_metric)
);

SELECT setval(
    pg_get_serial_sequence('fitness_goal', 'goal_id'),
    (SELECT MAX(goal_id) FROM fitness_goal)
);

SELECT setval(
    pg_get_serial_sequence('room', 'room_id'),
    (SELECT MAX(room_id) FROM room)
);

SELECT setval(
    pg_get_serial_sequence('session', 'session_id'),
    (SELECT MAX(session_id) FROM session)
);

SELECT setval(
    pg_get_serial_sequence('trainer_availability', 'availability_id'),
    (SELECT MAX(availability_id) FROM trainer_availability)
);

SELECT setval(
    pg_get_serial_sequence('equipment', 'equipment_id'),
    (SELECT MAX(equipment_id) FROM equipment)
);

SELECT setval(
    pg_get_serial_sequence('maintenance_issue', 'issue_id'),
    (SELECT MAX(issue_id) FROM maintenance_issue)
);
