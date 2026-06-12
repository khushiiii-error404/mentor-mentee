"""
db.py - single place to manage the MySQL connection.
Edit the user / password below to match your MySQL setup.
"""
import mysql.connector
from tkinter import messagebox

DB_CONFIG = {
    "host": "localhost",
   "user": "projectuser",  
    "password": "123",          # <-- change to your MySQL password
    "database": "mentor_mentee_db",
}


def get_connection():
    """Return a new connection, or None if it fails."""
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Could not connect:\n{e}")
        return None
