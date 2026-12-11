-- Студент бағасын болжау жүйесінің мәліметтер қоры (SQLite)
-- Кестелер: users, students, subjects, grades, predictions
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS predictions;
DROP TABLE IF EXISTS grades;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS users;

-- 1. Пайдаланушылар (жүйеге кіру, рөлдер)
CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL CHECK (role IN ('student', 'teacher', 'admin')),
    created_at    TEXT    NOT NULL DEFAULT (datetime('now'))
);

-- 2. Студенттер (аккаунты болмауы да мүмкін: user_id NULL)
CREATE TABLE students (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER UNIQUE REFERENCES users(id) ON DELETE SET NULL,
    full_name       TEXT    NOT NULL,
    group_name      TEXT    NOT NULL,
    enrollment_year INTEGER NOT NULL CHECK (enrollment_year BETWEEN 2000 AND 2100)
);

-- 3. Пәндер (әр пәнді бір оқытушы жүргізеді)
CREATE TABLE subjects (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL UNIQUE,
    credits    INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 10),
    teacher_id INTEGER NOT NULL REFERENCES users(id)
);

-- 4. Нақты бағалар (семестр бойынша)
CREATE TABLE grades (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id  INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    subject_id  INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    semester    TEXT    NOT NULL,
    attendance  REAL    NOT NULL CHECK (attendance BETWEEN 0 AND 100),
    homework    REAL    NOT NULL CHECK (homework   BETWEEN 0 AND 100),
    midterm     REAL    NOT NULL CHECK (midterm    BETWEEN 0 AND 100),
    final_score REAL    NOT NULL CHECK (final_score BETWEEN 0 AND 100),
    UNIQUE (student_id, subject_id, semester)
);

-- 5. Болжамдар (модель нәтижесі)
CREATE TABLE predictions (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id      INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE,
    subject_id      INTEGER NOT NULL REFERENCES subjects(id) ON DELETE CASCADE,
    made_by         INTEGER NOT NULL REFERENCES users(id),
    created_at      TEXT    NOT NULL DEFAULT (datetime('now')),
    attendance      REAL    NOT NULL CHECK (attendance  BETWEEN 0 AND 100),
    study_hours     REAL    NOT NULL CHECK (study_hours BETWEEN 0 AND 40),
    prev_score      REAL    NOT NULL CHECK (prev_score  BETWEEN 0 AND 100),
    homework        REAL    NOT NULL CHECK (homework    BETWEEN 0 AND 100),
    midterm         REAL    NOT NULL CHECK (midterm     BETWEEN 0 AND 100),
    predicted_score REAL    NOT NULL CHECK (predicted_score BETWEEN 0 AND 100),
    letter          TEXT    NOT NULL,
    risk            INTEGER NOT NULL DEFAULT 0 CHECK (risk IN (0, 1))
);

CREATE INDEX idx_grades_student      ON grades(student_id);
CREATE INDEX idx_predictions_student ON predictions(student_id);

-- ================= ТЕСТ ДЕРЕКТЕРІ (әр кестеге 5 жазба) =================
-- (құпиясөз хэштері — үлгі ғана, нақты құпиясөз емес)
INSERT INTO users (id, username, password_hash, role) VALUES
 (1, 'admin',     'sample$hash$admin', 'admin'),
 (2, 't.serikov', 'sample$hash$t1',    'teacher'),
 (3, 't.omarova', 'sample$hash$t2',    'teacher'),
 (4, 'aidos',     'sample$hash$s1',    'student'),
 (5, 'madina',    'sample$hash$s2',    'student');

INSERT INTO students (id, user_id, full_name, group_name, enrollment_year) VALUES
 (1, 4,    'Айдос Нұрланов',   'ИС-21', 2024),
 (2, 5,    'Мадина Әлібекова', 'ИС-21', 2024),
 (3, NULL, 'Ержан Сәрсенов',   'ИС-22', 2025),
 (4, NULL, 'Әлия Қасымова',    'ИС-22', 2025),
 (5, NULL, 'Нұрлан Темірбек',  'ИС-23', 2025);

INSERT INTO subjects (id, name, credits, teacher_id) VALUES
 (1, 'Бағдарламалау',        5, 2),
 (2, 'Дерекқорлар',          4, 2),
 (3, 'Жоғары математика',    5, 3),
 (4, 'Физика',               3, 3),
 (5, 'Ағылшын тілі',         3, 3);

INSERT INTO grades (id, student_id, subject_id, semester, attendance, homework, midterm, final_score) VALUES
 (1, 1, 1, '2026-1', 95, 95, 88, 92.0),
 (2, 1, 2, '2026-1', 92, 90, 85, 89.5),
 (3, 2, 1, '2026-1', 70, 60, 55, 61.0),
 (4, 2, 3, '2026-1', 75, 65, 60, 66.5),
 (5, 3, 1, '2026-1', 50, 40, 35, 42.0);

INSERT INTO predictions (id, student_id, subject_id, made_by, created_at, attendance, study_hours, prev_score, homework, midterm, predicted_score, letter, risk) VALUES
 (1, 1, 1, 2, '2026-12-01 10:00', 95, 14, 82, 95, 88, 90.8, 'A-', 0),
 (2, 2, 1, 2, '2026-12-01 10:05', 70,  6, 65, 60, 55, 60.4, 'C-', 0),
 (3, 3, 1, 2, '2026-12-01 10:10', 50,  2, 48, 40, 35, 40.9, 'F',  1),
 (4, 4, 2, 3, '2026-12-02 09:30', 88, 10, 75, 85, 72, 76.8, 'B-', 0),
 (5, 5, 3, 1, '2026-12-03 11:15', 45,  3, 50, 38, 40, 44.3, 'F',  1);
