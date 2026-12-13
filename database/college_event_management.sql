-- =====================================================================
-- College Event Management System - PostgreSQL reference schema
--
-- You do NOT need to run the table part of this file: the command
--     python manage.py migrate
-- creates all tables automatically from events/models.py.
-- This file is for your report/viva: it shows the 4 main tables, their
-- primary keys, foreign keys and constraints in plain SQL.
--
-- To create only the empty database (Step 1 of the README), run in psql:
--     CREATE DATABASE college_event_management;
-- =====================================================================

-- CREATE DATABASE college_event_management;
-- \c college_event_management

-- 1) USERS (students and admins) -------------------------------------
CREATE TABLE events_user (
    id           BIGSERIAL PRIMARY KEY,
    username     VARCHAR(150) NOT NULL UNIQUE,
    password     VARCHAR(128) NOT NULL,            -- hashed (PBKDF2), never plain text
    first_name   VARCHAR(150) NOT NULL DEFAULT '',
    last_name    VARCHAR(150) NOT NULL DEFAULT '',
    email        VARCHAR(254) NOT NULL DEFAULT '',
    role         VARCHAR(10)  NOT NULL DEFAULT 'student' CHECK (role IN ('student', 'admin')),
    phone        VARCHAR(15)  NOT NULL DEFAULT '',
    department   VARCHAR(80)  NOT NULL DEFAULT '',
    is_staff     BOOLEAN NOT NULL DEFAULT FALSE,
    is_superuser BOOLEAN NOT NULL DEFAULT FALSE,
    is_active    BOOLEAN NOT NULL DEFAULT TRUE,
    last_login   TIMESTAMPTZ,
    date_joined  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2) EVENTS ----------------------------------------------------------
CREATE TABLE events_event (
    id                    BIGSERIAL PRIMARY KEY,
    name                  VARCHAR(150) NOT NULL,
    description           TEXT NOT NULL,
    category              VARCHAR(20) NOT NULL DEFAULT 'other',
    date                  DATE NOT NULL,
    time                  TIME NOT NULL,
    venue                 VARCHAR(150) NOT NULL,
    image                 VARCHAR(100) NOT NULL DEFAULT '',   -- path of uploaded image
    max_participants      INTEGER NOT NULL DEFAULT 50 CHECK (max_participants >= 0),
    registration_deadline DATE NOT NULL,
    is_featured           BOOLEAN NOT NULL DEFAULT FALSE,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3) REGISTRATIONS (links a student to an event) ---------------------
CREATE TABLE events_registration (
    id            BIGSERIAL PRIMARY KEY,
    user_id       BIGINT NOT NULL REFERENCES events_user (id)  ON DELETE CASCADE,
    event_id      BIGINT NOT NULL REFERENCES events_event (id) ON DELETE CASCADE,
    status        VARCHAR(10) NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    registered_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    -- one student can register for one event only once (no duplicates)
    CONSTRAINT unique_user_event_registration UNIQUE (user_id, event_id)
);

-- 4) CONTACT MESSAGES ------------------------------------------------
CREATE TABLE events_contactmessage (
    id         BIGSERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL,
    email      VARCHAR(254) NOT NULL,
    message    TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Useful queries for the viva -----------------------------------------
-- Students registered for an event:
--   SELECT u.first_name, u.last_name, r.status
--   FROM events_registration r JOIN events_user u ON u.id = r.user_id
--   WHERE r.event_id = 1;
-- Seats left per event:
--   SELECT e.name, e.max_participants - COUNT(r.id) AS seats_left
--   FROM events_event e
--   LEFT JOIN events_registration r ON r.event_id = e.id AND r.status IN ('pending','approved')
--   GROUP BY e.id;
