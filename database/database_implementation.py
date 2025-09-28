# Database functions
import sqlite3
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()
def init_database():
    """Initialize SQLite database for feedback storage"""
    conn = sqlite3.connect(os.getenv("DATABASE_NAME","task_manager_feedback.db"))
   
    cursor = conn.cursor()

    # Supervisor feedback table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS supervisor_feedback (
            id INTEGER PRIMARY KEY,
            user_task TEXT,
            suggested_agent TEXT,
            user_response TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Agent feedback table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_feedback (
            id INTEGER PRIMARY KEY,
            agent_name TEXT,
            task TEXT,
            response TEXT,
            user_rating INTEGER,
            user_comments TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()

def store_supervisor_feedback(task: str, suggested_agent: str, user_response: str):
    """Store supervisor decision feedback"""
    conn = sqlite3.connect("task_manager_feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO supervisor_feedback (user_task, suggested_agent, user_response)
        VALUES (?, ?, ?)
    """, (task, suggested_agent, user_response))

    conn.commit()
    conn.close()

def store_agent_feedback(agent_name: str, task: str, response: str, rating: int, comments: str):
    """Store agent performance feedback"""
    conn = sqlite3.connect("task_manager_feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO agent_feedback (agent_name, task, response, user_rating, user_comments)
        VALUES (?, ?, ?, ?, ?)
    """, (agent_name, task, response, rating, comments))

    conn.commit()
    conn.close()

def get_supervisor_history(limit: int = 10):
    """Get recent supervisor decisions for learning"""
    conn = sqlite3.connect("task_manager_feedback.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT user_task, suggested_agent, user_response, timestamp
        FROM supervisor_feedback
        ORDER BY timestamp DESC
        LIMIT ?
    """, (limit,))

    results = cursor.fetchall()
    conn.close()
    return results