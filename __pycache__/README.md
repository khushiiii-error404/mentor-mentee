# Mentor-Mentee Management System

DBMS Mini Project — Python Tkinter (front-end) + MySQL (back-end).

## Files
- `database_setup.sql` — creates the database, 5 tables, the trigger, the stored procedure, and sample data.
- `db.py` — MySQL connection settings (edit your password here).
- `main.py` — the full Tkinter application (Login + Mentor + Student modules).

## Setup

1. Install the connector:
   ```
   pip install mysql-connector-python
   ```

2. Create the database (run once):
   ```
   mysql -u root -p < database_setup.sql
   ```

3. Open `db.py` and set your MySQL `password`.

4. Run the app:
   ```
   python main.py
   ```

## Login details
- **Mentor** — enter a Mentor ID (e.g. `1`)
- **Student** — enter a Student ID (e.g. `1`)

## What each module does
- **Mentor**: view assigned students, add attendance (auto percentage via trigger),
  give feedback, log meetings, list students below 75% attendance, and add new
  mentors/students from the **Manage** tab.
- **Student**: read-only report (profile, attendance, feedback, meetings) built
  using the `GenerateStudentReport` stored procedure.

## DBMS features used
- Constraints: PRIMARY KEY, FOREIGN KEY, UNIQUE, NOT NULL, CHECK, ENUM, DEFAULT
- Trigger: `update_attendance_percentage` (AFTER INSERT on Attendance)
- Stored procedure: `GenerateStudentReport` (returns 4 result sets)
- Joins and aggregate functions inside the procedure/queries
