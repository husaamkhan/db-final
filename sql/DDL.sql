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
