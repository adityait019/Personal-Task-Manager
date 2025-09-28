from database import database_implementation
from typing import List
from langchain_core.tools import tool

@tool
def init_db() -> str:
    """Initialize the database for feedback storage"""
    database_implementation.init_database()
    return "Database initialized successfully."
@tool
def store_supervisor_feedback(task: str, suggested_agent: str, user_response: str) -> str:
    """Store supervisor decision feedback"""
    database_implementation.store_supervisor_feedback(task, suggested_agent, user_response)
    return "Supervisor feedback stored successfully."

@tool
def store_agent_feedback(agent_name: str, task: str, response: str, rating: int, comments: str) -> str:
    """Store agent performance feedback"""
    database_implementation.store_agent_feedback(agent_name, task, response, rating, comments)
    return "Agent feedback stored successfully."

@tool
def fetch_supervisor_feedback(top_limit:int) -> List[str]:
    """Fetch top N supervisor feedback entries"""
    feedback = database_implementation.get_supervisor_history(top_limit)
    return feedback if feedback else ["No supervisor feedback found."]

