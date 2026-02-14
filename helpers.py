'''Python file containing helper functions for the application'''
import sqlite3
from flask import redirect, render_template, session, g 
from functools import wraps
from datetime import datetime, timedelta

def login_required(f):
    """Decorate routes to require login"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)

    return decorated_function

# chatgpt aided
def get_db(DATABASE):
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
    return g.db


def calculate_streak(user_id, habit_id):
    # Returns the most recent streak of a habit. If the user has not logged the 
    # habit for two days, the streak is reset to 0.
    db = get_db('/path/to/habits.db')
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT datetime FROM logs
        WHERE user_id = ? AND habit_id = ?
        ORDER BY datetime DESC
    """, (user_id, habit_id))

    print(user_id, habit_id)    
    
    logs = cursor.fetchall()
    print(logs)
    if not logs:
        return 0
    
    streak = 1
    last_date = datetime.strptime(logs[0][0], '%Y-%m-%d %H:%M:%S').date()
    print(last_date)

    for log in logs[1:]:
        current_date = datetime.strptime(log[0], '%Y-%m-%d %H:%M:%S').date()
        print(current_date)
        if (last_date - current_date).days <= 1:
            streak += 1
        else:
            break
        last_date = current_date
    
    # Check if the current date is two days later than the last recorded log
    if (datetime.now().date() - last_date).days > 2:
        streak = 0
    
    print(streak)
    return streak

def is_habit_logged_today(user_id, habit_id):
    # Check if a particular habit has been logged today
    db = get_db('/path/to/habits.db')
    cursor = db.cursor()
    
    cursor.execute("""
        SELECT datetime FROM logs
        WHERE user_id = ? AND habit_id = ?
        ORDER BY datetime DESC
        LIMIT 1
    """, (user_id, habit_id))
    
    log = cursor.fetchone()
    if log:
        last_log_date = datetime.strptime(log[0], '%Y-%m-%d %H:%M:%S').date()
        if last_log_date == datetime.now().date():
            return True
    return False