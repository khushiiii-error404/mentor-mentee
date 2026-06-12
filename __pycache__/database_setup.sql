-- ============================================================
-- Mentor-Mentee Management System  - Database Setup
-- Run this once in MySQL before starting the Python app.
--   mysql -u root -p < database_setup.sql
-- ============================================================

DROP DATABASE IF EXISTS mentor_mentee_db;
CREATE DATABASE mentor_mentee_db;
USE mentor_mentee_db;

-- ---------- Table 1: Mentors ----------
CREATE TABLE Mentors (
    Mentor_ID   INT AUTO_INCREMENT PRIMARY KEY,
    Mentor_Name VARCHAR(100) NOT NULL,
    Department  VARCHAR(50)  NOT NULL,
    Email       VARCHAR(100) UNIQUE NOT NULL,
    Phone       VARCHAR(15)  NOT NULL
);

-- ---------- Table 2: Students ----------
CREATE TABLE Students (
    Student_ID             INT AUTO_INCREMENT PRIMARY KEY,
    Name                   VARCHAR(100) NOT NULL,
    USN                    VARCHAR(20)  UNIQUE NOT NULL,
    Department             VARCHAR(50)  NOT NULL,
    Semester               INT NOT NULL CHECK (Semester BETWEEN 1 AND 8),
    Attendance_Percentage  DECIMAL(5,2) DEFAULT 0.00,
    Mentor_ID              INT,
    FOREIGN KEY (Mentor_ID) REFERENCES Mentors(Mentor_ID)
);

-- ---------- Table 3: Meetings ----------
CREATE TABLE Meetings (
    Meeting_ID      INT AUTO_INCREMENT PRIMARY KEY,
    Mentor_ID       INT,
    Student_ID      INT,
    Meeting_Date    DATE,
    Discussion_Topic VARCHAR(255),
    FOREIGN KEY (Mentor_ID)  REFERENCES Mentors(Mentor_ID),
    FOREIGN KEY (Student_ID) REFERENCES Students(Student_ID)
);

-- ---------- Table 4: Attendance ----------
CREATE TABLE Attendance (
    Attendance_ID     INT AUTO_INCREMENT PRIMARY KEY,
    Student_ID        INT,
    Subject           VARCHAR(100),
    Classes_Conducted INT,
    Classes_Attended  INT,
    FOREIGN KEY (Student_ID) REFERENCES Students(Student_ID)
);

-- ---------- Table 5: Feedback ----------
CREATE TABLE Feedback (
    Feedback_ID        INT AUTO_INCREMENT PRIMARY KEY,
    Mentor_ID          INT,
    Student_ID         INT,
    Remarks            VARCHAR(255),
    Performance_Status ENUM('Excellent','Good','Average','Poor'),
    FOREIGN KEY (Mentor_ID)  REFERENCES Mentors(Mentor_ID),
    FOREIGN KEY (Student_ID) REFERENCES Students(Student_ID)
);

-- ============================================================
-- Trigger: auto-update attendance percentage after each insert
-- ============================================================
DELIMITER $$
CREATE TRIGGER update_attendance_percentage
AFTER INSERT ON Attendance FOR EACH ROW
BEGIN
    DECLARE total_c INT;
    DECLARE total_a INT;
    SELECT SUM(Classes_Conducted), SUM(Classes_Attended)
      INTO total_c, total_a FROM Attendance
     WHERE Student_ID = NEW.Student_ID;
    UPDATE Students
       SET Attendance_Percentage = IF(total_c > 0, (total_a/total_c)*100, 0)
     WHERE Student_ID = NEW.Student_ID;
END$$
DELIMITER ;

-- ============================================================
-- Stored Procedure: full progress report for one student
-- ============================================================
DELIMITER $$
CREATE PROCEDURE GenerateStudentReport(IN p_id INT)
BEGIN
   SELECT Name,
       USN,
       Attendance_Percentage,
       (SELECT Mentor_Name
          FROM Mentors
         WHERE Mentor_ID = Students.Mentor_ID) AS Mentor_Name
        FROM Students
    WHERE Student_ID = p_id;

    SELECT Subject, Classes_Conducted, Classes_Attended,
           ROUND((Classes_Attended/Classes_Conducted)*100,2) AS Pct
      FROM Attendance WHERE Student_ID = p_id;

    SELECT Remarks, Performance_Status FROM Feedback
     WHERE Student_ID = p_id ORDER BY Feedback_ID DESC;

    SELECT Meeting_Date, Discussion_Topic FROM Meetings
     WHERE Student_ID = p_id ORDER BY Meeting_Date DESC;
END$$
DELIMITER ;

-- ============================================================
-- Sample data
-- ============================================================
INSERT INTO Mentors (Mentor_Name, Department, Email, Phone) VALUES
('Prof Prathima M G', 'CSE', 'prathima@bit.edu.in', '9000000001'),
('Prof Manjushree N S', 'CSE', 'manjushree@bit.edu.in', '9000000002');

INSERT INTO Students (Name, USN, Department, Semester, Mentor_ID) VALUES
('Khushi Bhure',    '1BI24CS103', 'CSE', 3, 1),
('K Mohd Ashhar',   '1BI24CS090', 'CSE', 3, 1),
('Suvidhya Jagtap', '1BI24CS082', 'CSE', 3, 2);
