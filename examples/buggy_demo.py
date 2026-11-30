import sqlite3
import subprocess

DB_PASSWORD = "admin123"


def get_user(db_path, username):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE name = '" + username + "'")
    return cursor.fetchone()


def run_command(user_input):
    return subprocess.run("ls " + user_input, shell=True, capture_output=True)


def average(numbers):
    return sum(numbers) / len(numbers)