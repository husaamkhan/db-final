
#!/bin/bash

set -e

# ========================================================================
# DATABASE CONFIGURATION
# ========================================================================

DB_NAME="system_db"
DB_USER="app_user"
DB_PASSWORD="password"


# ========================================================================
# CREATE DATABASE USER
# ========================================================================

echo "Setting up PostgreSQL user..."

sudo -u postgres psql -v ON_ERROR_STOP=1 \
    -v db_user="$DB_USER" \
    -v db_password="$DB_PASSWORD" <<'SQL'

SELECT format(
    'CREATE ROLE %I LOGIN PASSWORD %L',
    :'db_user',
    :'db_password'
)
WHERE NOT EXISTS (
    SELECT FROM pg_roles WHERE rolname = :'db_user'
)
\gexec

ALTER ROLE :"db_user" WITH LOGIN PASSWORD :'db_password';

SQL


# ========================================================================
# CREATE DATABASE
# ========================================================================

if sudo -u postgres psql -tAc \
    "SELECT 1 FROM pg_database WHERE datname = '$DB_NAME'" | grep -q 1; then

    read -r -p "Database '$DB_NAME' already exists. Recreate it? [y/N] " answer

    if [[ "$answer" != "y" && "$answer" != "Y" ]]; then
        echo "Setup cancelled."
        exit 0
    fi

    sudo -u postgres dropdb "$DB_NAME"
fi

sudo -u postgres createdb -O "$DB_USER" "$DB_NAME"

echo "Creating database schema..."


# ========================================================================
# SCHEMA
# ========================================================================

sudo -u postgres psql -v ON_ERROR_STOP=1 -d "$DB_NAME" <<'SQL'

CREATE EXTENSION IF NOT EXISTS btree_gist;

SET ROLE app_user;


-- ========================================================================
-- USER TABLES
-- ========================================================================

CREATE TABLE app_user (
    user_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username    VARCHAR(50) NOT NULL UNIQUE,
    password    VARCHAR(255) NOT NULL,
    email       VARCHAR(255) NOT NULL UNIQUE,
    first_name  VARCHAR(100) NOT NULL,
    last_name   VARCHAR(100) NOT NULL
);

CREATE TABLE member (
    user_id        INTEGER PRIMARY KEY REFERENCES app_user(user_id) ON DELETE CASCADE,
    date_of_birth  DATE NOT NULL CHECK (date_of_birth <= CURRENT_DATE)
);

CREATE TABLE trainer (
    user_id  INTEGER PRIMARY KEY REFERENCES app_user(user_id) ON DELETE CASCADE
);

CREATE TABLE admin_staff (
    user_id  INTEGER PRIMARY KEY REFERENCES app_user(user_id) ON DELETE CASCADE
);


-- ========================================================================
-- HEALTH METRICS
-- ========================================================================

CREATE TABLE health_metric (
    metric_id     INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    member_id     INTEGER NOT NULL REFERENCES member(user_id),
    height_cm     NUMERIC(5,2) NOT NULL CHECK (height_cm > 0),
    weight_kg     NUMERIC(5,2) NOT NULL CHECK (weight_kg > 0),
    heart_rate    INTEGER NOT NULL CHECK (heart_rate > 0),
    body_fat_pct  NUMERIC(4,1) NOT NULL CHECK (body_fat_pct BETWEEN 0 AND 100),
    recorded_at   TIMESTAMP NOT NULL DEFAULT now()
);


-- ========================================================================
-- FITNESS GOALS
-- ========================================================================

CREATE TABLE fitness_goal (
    goal_id       INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    member_id     INTEGER NOT NULL REFERENCES member(user_id) ON DELETE CASCADE,
    goal_type     VARCHAR(50) NOT NULL,
    target_value  NUMERIC(6,2) NOT NULL CHECK (target_value > 0),
    status        VARCHAR(20) NOT NULL DEFAULT 'active'
                  CHECK (status IN ('active', 'achieved', 'abandoned'))
);


-- ========================================================================
-- TRAINER AVAILABILITY
-- ========================================================================

CREATE TABLE trainer_availability (
    availability_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trainer_id       INTEGER NOT NULL REFERENCES trainer(user_id) ON DELETE CASCADE,
    is_recurring     BOOLEAN NOT NULL DEFAULT TRUE,
    day_of_week      SMALLINT,
    specific_date    DATE,
    start_time       TIME NOT NULL,
    end_time         TIME NOT NULL,

    CHECK (end_time > start_time),

    CHECK (
        (is_recurring = TRUE
            AND day_of_week IS NOT NULL
            AND day_of_week BETWEEN 0 AND 6
            AND specific_date IS NULL)
        OR
        (is_recurring = FALSE
            AND day_of_week IS NULL
            AND specific_date IS NOT NULL)
    ),

    -- Recurring availability cannot overlap on the same weekday.
    EXCLUDE USING gist (
        trainer_id WITH =,
        day_of_week WITH =,
        tsrange(
            DATE '2000-01-01' + start_time,
            DATE '2000-01-01' + end_time
        ) WITH &&
    ) WHERE (is_recurring = TRUE),

    -- One-time availability cannot overlap on the same date.
    EXCLUDE USING gist (
        trainer_id WITH =,
        specific_date WITH =,
        tsrange(
            specific_date + start_time,
            specific_date + end_time
        ) WITH &&
    ) WHERE (is_recurring = FALSE)
);


-- ========================================================================
-- ROOMS
-- ========================================================================

CREATE TABLE room (
    room_id   INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      VARCHAR(100) NOT NULL UNIQUE,
    capacity  INTEGER NOT NULL CHECK (capacity > 0)
);


-- ========================================================================
-- SESSIONS
-- ========================================================================

CREATE TABLE session (
    session_id           INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    trainer_id           INTEGER NOT NULL REFERENCES trainer(user_id),
    room_id              INTEGER NOT NULL REFERENCES room(room_id),
    created_by_admin_id  INTEGER REFERENCES admin_staff(user_id),

    name                 VARCHAR(100),
    session_type         VARCHAR(10) NOT NULL
                         CHECK (session_type IN ('personal', 'group')),

    start_time           TIMESTAMP NOT NULL,
    end_time             TIMESTAMP NOT NULL,

    capacity             INTEGER NOT NULL CHECK (capacity > 0),

    status               VARCHAR(20) NOT NULL DEFAULT 'scheduled'
                         CHECK (status IN ('scheduled', 'cancelled', 'completed')),

    CHECK (end_time > start_time),

    CHECK (
        (session_type = 'personal' AND capacity = 1 AND name IS NULL)
        OR
        (session_type = 'group' AND name IS NOT NULL)
    ),

    -- A room cannot be double-booked.
    CONSTRAINT no_room_overlap EXCLUDE USING gist (
        room_id WITH =,
        tsrange(start_time, end_time) WITH &&
    ) WHERE (status <> 'cancelled'),

    -- A trainer cannot be double-booked.
    CONSTRAINT no_trainer_overlap EXCLUDE USING gist (
        trainer_id WITH =,
        tsrange(start_time, end_time) WITH &&
    ) WHERE (status <> 'cancelled')
);


-- ========================================================================
-- BOOKINGS
-- ========================================================================

CREATE TABLE books (
    member_id   INTEGER NOT NULL REFERENCES member(user_id) ON DELETE CASCADE,
    session_id  INTEGER NOT NULL REFERENCES session(session_id) ON DELETE CASCADE,

    PRIMARY KEY (member_id, session_id)
);


-- ========================================================================
-- EQUIPMENT
-- ========================================================================

CREATE TABLE equipment (
    equipment_id  INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          VARCHAR(100) NOT NULL,
    status        VARCHAR(20) NOT NULL DEFAULT 'operational'
                  CHECK (status IN (
                      'operational',
                      'needs_repair',
                      'under_repair',
                      'out_of_service'
                  ))
);


-- ========================================================================
-- MAINTENANCE ISSUES
-- ========================================================================

CREATE TABLE maintenance_issue (
    issue_id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    equipment_id INTEGER REFERENCES equipment(equipment_id),
    room_id INTEGER REFERENCES room(room_id),
    assigned_admin_id INTEGER REFERENCES admin_staff(user_id),
    description TEXT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'open'
        CHECK (status IN ('open', 'in_progress', 'resolved')),
    resolved_at TIMESTAMP,

    CHECK (equipment_id IS NOT NULL OR room_id IS NOT NULL),
    CHECK ((status = 'resolved') = (resolved_at IS NOT NULL))
);


-- ========================================================================
-- INDEXES
-- ========================================================================

CREATE INDEX idx_session_room_start
    ON session (room_id, start_time);

CREATE INDEX idx_session_trainer_start
    ON session (trainer_id, start_time);

CREATE INDEX idx_health_metric_member
    ON health_metric (member_id, recorded_at DESC);

CREATE INDEX idx_books_session
    ON books (session_id);

CREATE INDEX idx_session_start
    ON session (start_time);

CREATE INDEX idx_fitness_goal_member
    ON fitness_goal (member_id);

CREATE INDEX idx_maintenance_equipment
    ON maintenance_issue (equipment_id);

CREATE INDEX idx_maintenance_open
    ON maintenance_issue (status)
    WHERE status <> 'resolved';


-- ========================================================================
-- SESSION RULES
-- ========================================================================

CREATE FUNCTION check_session_rules() RETURNS trigger AS $$
DECLARE
    room_cap INTEGER;
BEGIN
    IF NEW.status = 'cancelled' THEN
        RETURN NEW;
    END IF;

    SELECT capacity
    INTO room_cap
    FROM room
    WHERE room_id = NEW.room_id;

    IF NEW.capacity > room_cap THEN
        RAISE EXCEPTION
            'Session capacity (%) exceeds room capacity (%)',
            NEW.capacity, room_cap;
    END IF;

    IF NEW.start_time::date <> NEW.end_time::date THEN
        RAISE EXCEPTION 'A session must start and end on the same day';
    END IF;

    IF NOT EXISTS (
        SELECT 1
        FROM trainer_availability a
        WHERE a.trainer_id = NEW.trainer_id
          AND (
              (
                  a.is_recurring = TRUE
                  AND a.day_of_week = EXTRACT(DOW FROM NEW.start_time)
              )
              OR
              (
                  a.is_recurring = FALSE
                  AND a.specific_date = NEW.start_time::date
              )
          )
          AND a.start_time <= NEW.start_time::time
          AND a.end_time >= NEW.end_time::time
    ) THEN
        RAISE EXCEPTION
            'Trainer % is not available at that time',
            NEW.trainer_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_session_rules
    BEFORE INSERT OR UPDATE ON session
    FOR EACH ROW EXECUTE FUNCTION check_session_rules();


-- ========================================================================
-- BOOKING RULES
-- ========================================================================

CREATE FUNCTION check_booking_rules() RETURNS trigger AS $$
DECLARE
    s session%ROWTYPE;
    booked INTEGER;
BEGIN
    SELECT *
    INTO s
    FROM session
    WHERE session_id = NEW.session_id
    FOR UPDATE;

    IF s.status <> 'scheduled' THEN
        RAISE EXCEPTION
            'Session % is not open for booking',
            NEW.session_id;
    END IF;

    SELECT COUNT(*)
    INTO booked
    FROM books
    WHERE session_id = NEW.session_id;

    IF booked >= s.capacity THEN
        RAISE EXCEPTION
            'Session % is full',
            NEW.session_id;
    END IF;

    IF EXISTS (
        SELECT 1
        FROM books b
        JOIN session o ON o.session_id = b.session_id
        WHERE b.member_id = NEW.member_id
          AND o.status <> 'cancelled'
          AND tsrange(o.start_time, o.end_time)
              && tsrange(s.start_time, s.end_time)
    ) THEN
        RAISE EXCEPTION
            'Member % already has a session at that time',
            NEW.member_id;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_books_rules
    BEFORE INSERT ON books
    FOR EACH ROW EXECUTE FUNCTION check_booking_rules();


-- ========================================================================
-- VIEWS
-- ========================================================================

CREATE VIEW trainer_schedule AS
SELECT
    s.trainer_id,
    s.session_id,
    s.session_type,
    s.name,
    s.start_time,
    s.end_time,
    r.name AS room_name,
    s.status,
    s.capacity,
    COUNT(b.member_id) AS booked
FROM session s
JOIN room r ON r.room_id = s.room_id
LEFT JOIN books b ON b.session_id = s.session_id
GROUP BY s.session_id, r.name;


SQL


# ========================================================================
# SEED DATA
# ========================================================================

echo "Inserting seed data..."


sudo -u postgres psql -v ON_ERROR_STOP=1 -d "$DB_NAME" <<'SQL'

SET ROLE app_user;


-- ========================================================================
-- USERS
-- ========================================================================

INSERT INTO app_user (
    user_id, username, password, email, first_name, last_name
)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 'john',   'password123', 'john@example.com',   'John',  'Doe'),
    (2, 'sarah',  'password123', 'sarah@example.com',  'Sarah', 'Smith'),
    (3, 'alex',   'password123', 'alex@example.com',   'Alex',  'Brown'),
    (4, 'emily',  'password123', 'emily@example.com',  'Emily', 'Jones'),
    (5, 'admin',  'password123', 'admin@example.com',  'Admin', 'User');


INSERT INTO member (user_id, date_of_birth)
VALUES
    (1, '2002-05-15'),
    (2, '2001-09-22');


INSERT INTO trainer (user_id)
VALUES (3), (4);


INSERT INTO admin_staff (user_id)
VALUES (5);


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
    (2, 1, 77.8, 70, 18.9, 178, '2026-11-27 10:15:00'),
    (3, 1, 77.2, 68, 18.5, 178, '2026-12-04 08:45:00'),
    (4, 2, 65.2, 76, 25.1, 165, '2026-11-21 11:00:00'),
    (5, 2, 64.8, 74, 24.8, 165, '2026-11-28 11:30:00'),
    (6, 2, 64.5, 73, 24.5, 165, '2026-12-04 09:00:00');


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
    (3, 1, 'weight',     80.0, 'achieved'),
    (4, 2, 'weight',     70.0, 'active'),
    (5, 2, 'heart_rate', 68.0, 'active'),
    (6, 2, 'weight',     65.0, 'achieved');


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
    (105, 'Training Room 2', 5),
    (106, 'Studio 4',        5),
    (107, 'Studio 5',        5),
    (108, 'Studio 6',        5),
    (109, 'Studio 7',        5),
    (110, 'Studio 8',        5);


-- ========================================================================
-- TRAINER AVAILABILITY
-- ========================================================================

INSERT INTO trainer_availability (
    availability_id, trainer_id, is_recurring,
    day_of_week, specific_date, start_time, end_time
)
OVERRIDING SYSTEM VALUE
VALUES
    -- Alex: Monday, 9 AM - 12 PM
    (1, 3, TRUE,  1, NULL,         '09:00', '12:00'),

    -- Alex: Wednesday, 1 PM - 5 PM
    (2, 3, TRUE,  3, NULL,         '13:00', '17:00'),

    -- Alex: December 8, 11 AM - 2 PM
    (3, 3, FALSE, NULL, '2026-12-08', '11:00', '14:00'),

    -- Emily: Tuesday, 10 AM - 2 PM
    (4, 4, TRUE,  2, NULL,         '10:00', '14:00'),

    -- Emily: Thursday, 1 PM - 5 PM
    (5, 4, TRUE,  4, NULL,         '13:00', '17:00'),

    -- Emily: December 12, 9 AM - 12 PM
    (6, 4, FALSE, NULL, '2026-12-12', '09:00', '12:00');


-- ========================================================================
-- GROUP FITNESS SESSIONS
-- ========================================================================

-- All sessions are group fitness classes.
-- Original personal sessions have been converted to group classes.
-- Dates/times have been adjusted to satisfy trainer availability.
-- No trainer or room is double-booked.

INSERT INTO session (
    session_id, trainer_id, room_id, created_by_admin_id,
    name, session_type, start_time, end_time, capacity, status
)
OVERRIDING SYSTEM VALUE
VALUES
    -- Alex: Monday, December 7
    (1, 3, 104, 5, 'Group Fitness', 'group',
     '2026-12-07 10:00:00', '2026-12-07 11:00:00', 5, 'completed'),

    -- Alex: Wednesday, November 25
    (2, 3, 108, 5, 'Group Fitness', 'group',
     '2026-11-25 14:00:00', '2026-11-25 15:00:00', 5, 'completed'),

    -- Alex: Tuesday, December 8 (one-time availability)
    (3, 3, 102, 5, 'Group Fitness', 'group',
     '2026-12-08 11:00:00', '2026-12-08 12:00:00', 5, 'scheduled'),

    -- Emily: Tuesday, December 8
    (4, 4, 108, 5, 'Group Fitness', 'group',
     '2026-12-08 12:00:00', '2026-12-08 13:00:00', 5, 'scheduled'),

    -- Emily: Saturday, December 12 (one-time availability)
    (5, 4, 106, 5, 'Group Fitness', 'group',
     '2026-12-12 09:00:00', '2026-12-12 10:00:00', 5, 'scheduled'),

    -- Emily: Thursday, December 10
    (6, 4, 105, 5, 'Group Fitness', 'group',
     '2026-12-10 13:00:00', '2026-12-10 14:00:00', 5, 'scheduled'),

    -- Alex: Monday, December 7
    (7, 3, 107, 5, 'Group Fitness', 'group',
     '2026-12-07 09:00:00', '2026-12-07 10:00:00', 5, 'completed'),

    -- Alex: Wednesday, December 9
    (8, 3, 109, 5, 'Group Fitness', 'group',
     '2026-12-09 13:00:00', '2026-12-09 14:00:00', 5, 'scheduled'),

    -- Alex: Tuesday, December 8 (one-time availability)
    (9, 3, 110, 5, 'Group Fitness', 'group',
     '2026-12-08 12:30:00', '2026-12-08 13:30:00', 5, 'scheduled');


-- ========================================================================
-- BOOKINGS
-- ========================================================================

-- Temporarily disable booking validation so seed data can preserve
-- member booking conflicts if they are present in the seed data.

ALTER TABLE books DISABLE TRIGGER trg_books_rules;

INSERT INTO books (member_id, session_id)
VALUES
    (1, 1),
    (1, 2),
    (1, 3),
    (1, 4),
    (2, 2),
    (2, 5),
    (2, 6);

ALTER TABLE books ENABLE TRIGGER trg_books_rules;


-- ========================================================================
-- EQUIPMENT
-- ========================================================================

INSERT INTO equipment (equipment_id, name, status)
OVERRIDING SYSTEM VALUE
VALUES
    (1, 'Treadmill',          'operational'),
    (2, 'Exercise Bike',      'operational'),
    (3, 'Bench Press',        'needs_repair'),
    (4, 'Leg Press Machine',  'operational'),
    (5, 'Rowing Machine',     'operational');


-- No maintenance issues in the original mock data.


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


SQL


echo ""
echo "Database setup completed successfully."
echo "Database: $DB_NAME"
echo "PostgreSQL user: $DB_USER"

