"""SQLite database implementation for task manager feedback and learning"""

import sqlite3
import os
import os
import sqlite3
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

def init_database():
    """Initialize the SQLite database with required tables"""
    db_name = os.getenv("DATABASE_NAME", "task_manager_feedback.db")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    # Create supervisor feedback table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS supervisor_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_description TEXT NOT NULL,
            suggested_agent TEXT NOT NULL,
            user_response TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Create agent feedback table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_name TEXT NOT NULL,
            task_description TEXT NOT NULL,
            response TEXT NOT NULL,
            user_rating INTEGER NOT NULL,
            user_comments TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def store_supervisor_feedback(task: str, suggested_agent: str, user_response: str):
    """Store supervisor decision feedback"""
    db_name = os.getenv("DATABASE_NAME", "task_manager_feedback.db")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO supervisor_feedback (task_description, suggested_agent, user_response)
        VALUES (?, ?, ?)
    """, (task, suggested_agent, user_response))
    
    conn.commit()
    conn.close()

def get_supervisor_history(limit: int = 10):
    """Get recent supervisor decision history"""
    db_name = os.getenv("DATABASE_NAME", "task_manager_feedback.db")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT task_description, suggested_agent, user_response, timestamp
        FROM supervisor_feedback
        ORDER BY timestamp DESC
        LIMIT ?
    """, (limit,))
    
    results = cursor.fetchall()
    conn.close()
    
    return results

def store_agent_feedback(agent_name: str, task: str, response: str, rating: int, comments: str = ""):
    """Store agent performance feedback"""
    db_name = os.getenv("DATABASE_NAME", "task_manager_feedback.db")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO agent_feedback (agent_name, task_description, response, user_rating, user_comments)
        VALUES (?, ?, ?, ?, ?)
    """, (agent_name, task, response, rating, comments))
    
    conn.commit()
    conn.close()

from typing import Optional
def get_agent_performance(agent_name: Optional[str] = None):
    """Get agent performance statistics"""
    db_name = os.getenv("DATABASE_NAME", "task_manager_feedback.db")
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    if agent_name:
        cursor.execute("""
            SELECT AVG(user_rating) as avg_rating, COUNT(*) as total_tasks
            FROM agent_feedback
            WHERE agent_name = ?
        """, (agent_name,))
    else:
        cursor.execute("""
            SELECT agent_name, AVG(user_rating) as avg_rating, COUNT(*) as total_tasks
            FROM agent_feedback
            GROUP BY agent_name
        """)
    
    results = cursor.fetchall()
    conn.close()
    
    return results