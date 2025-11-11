-- Sample Data

INSERT OR IGNORE INTO Plans(plan_id, plan_name, duration_months, price) VALUES
(1, 'Weight Loss', 3, 3000),
(2, 'Muscle Gain', 6, 5000),
(3, 'General Fitness', 1, 1000);

INSERT OR IGNORE INTO Members(mid, name, age, join_date, plan_id) VALUES
(1, 'Vinesh', 22, '2025-01-10', 1),
(2, 'Amit', 25, '2025-02-02', 2),
(3, 'Sara', 20, '2025-03-01', 3);

INSERT OR IGNORE INTO Trainers(tid, name, speciality) VALUES
(1, 'Rakesh', 'Strength'),
(2, 'Priya', 'Cardio'),
(3, 'John', 'Functional');

INSERT OR IGNORE INTO Sessions(sid, mid, tid, session_date, goal) VALUES
(1, 1, 1, '2025-03-05', 'Fat burn'),
(2, 1, 2, '2025-03-07', 'Endurance'),
(3, 2, 1, '2025-03-08', 'Bulk'),
(4, 3, 3, '2025-03-09', 'Core stability');
