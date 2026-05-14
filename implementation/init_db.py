from __future__ import annotations

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "sqlite_lab.db"

SCHEMA_SQL = """
DROP TABLE IF EXISTS enrollments;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cohort TEXT NOT NULL,
    age INTEGER NOT NULL,
    score REAL NOT NULL
);

CREATE TABLE courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    instructor TEXT NOT NULL
);

CREATE TABLE enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    status TEXT NOT NULL,
    final_grade REAL,
    FOREIGN KEY (student_id) REFERENCES students(id),
    FOREIGN KEY (course_id) REFERENCES courses(id)
);
"""

SEED_SQL = """
INSERT INTO students (name, cohort, age, score) VALUES
    ('Alice Nguyen', 'A1', 21, 88.5),
    ('Bao Tran', 'A1', 22, 91.0),
    ('Chau Le', 'B2', 20, 76.5),
    ('Dung Pham', 'B2', 23, 84.0),
    ('Emi Vo', 'C3', 21, 95.0);

INSERT INTO courses (code, title, instructor) VALUES
    ('SQL101', 'Intro to SQL', 'Dr. Martin'),
    ('MCP201', 'MCP Integration Lab', 'Ms. Harper'),
    ('ML310', 'Applied Machine Learning', 'Dr. Singh');

INSERT INTO enrollments (student_id, course_id, status, final_grade) VALUES
    (1, 1, 'completed', 89.0),
    (1, 2, 'completed', 92.0),
    (2, 2, 'completed', 94.0),
    (3, 1, 'completed', 74.0),
    (4, 3, 'active', NULL),
    (5, 2, 'completed', 97.5);
"""


def create_database(db_path: str | Path = DB_PATH) -> Path:
    target_path = Path(db_path)
    target_path.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(target_path) as connection:
        connection.executescript(SCHEMA_SQL)
        connection.executescript(SEED_SQL)
        connection.commit()

    return target_path


if __name__ == "__main__":
    path = create_database()
    print(path)
