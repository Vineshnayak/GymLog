-- Schema: GymLog

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Plans (
  plan_id INTEGER PRIMARY KEY,
  plan_name TEXT NOT NULL UNIQUE,
  duration_months INTEGER NOT NULL CHECK(duration_months > 0),
  price INTEGER NOT NULL CHECK(price >= 0)
);

CREATE TABLE IF NOT EXISTS Members (
  mid INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  age INTEGER CHECK(age >= 0),
  join_date TEXT NOT NULL,
  plan_id INTEGER,
  FOREIGN KEY (plan_id) REFERENCES Plans(plan_id)
);

CREATE TABLE IF NOT EXISTS Trainers (
  tid INTEGER PRIMARY KEY,
  name TEXT NOT NULL,
  speciality TEXT
);

CREATE TABLE IF NOT EXISTS Sessions (
  sid INTEGER PRIMARY KEY,
  mid INTEGER NOT NULL,
  tid INTEGER NOT NULL,
  session_date TEXT NOT NULL,
  goal TEXT,
  FOREIGN KEY (mid) REFERENCES Members(mid) ON DELETE CASCADE,
  FOREIGN KEY (tid) REFERENCES Trainers(tid) ON DELETE CASCADE
);

-- View: trainer daily schedule
CREATE VIEW IF NOT EXISTS trainer_schedule AS
SELECT t.name AS trainer, s.session_date, m.name AS member, s.goal
FROM Sessions s
JOIN Trainers t ON t.tid = s.tid
JOIN Members m ON m.mid = s.mid;

-- Trigger: When a member changes plan, shift join_date by +1 month (demo behavior)
DROP TRIGGER IF EXISTS extend_membership;
CREATE TRIGGER extend_membership
AFTER UPDATE OF plan_id ON Members
FOR EACH ROW
WHEN NEW.plan_id != OLD.plan_id
BEGIN
    UPDATE Members
    SET join_date = date(OLD.join_date, '+1 month')
    WHERE mid = NEW.mid;
END;
