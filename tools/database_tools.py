from database.database_implementation import (
    init_database,
    store_supervisor_feedback,
    get_supervisor_history,
    store_agent_feedback
)
from typing import List
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from typing import Optional

@tool
def init_db() -> str:
    """Initialize the database for feedback storage"""
    try:
        init_database()
        return "Database initialized successfully."
    except Exception as e:
        return f"Database initialization failed: {e}"

@tool
def store_supervisor_feedback_tool(task: str, suggested_agent: str, user_response: str) -> str:
    """Store supervisor decision feedback"""
    try:
        store_supervisor_feedback(task, suggested_agent, user_response)
        return "Supervisor feedback stored successfully."
    except Exception as e:
        return f"Failed to store supervisor feedback: {e}"

@tool
def fetch_supervisor_feedback(top_limit: int) -> List[str]:
    """Fetch top N supervisor feedback entries"""
    try:
        feedback = get_supervisor_history(top_limit)
        
        if feedback:
            # Format tuples as strings for easier parsing
            return [f"{task}|{agent}|{response}|{timestamp}" 
                    for task, agent, response, timestamp in feedback]
        return ["No supervisor feedback found."]
    except Exception as e:
        return [f"Error fetching supervisor feedback: {e}"]

# Enhanced versions with RunnableConfig support
@tool
async def init_db_enhanced(config: Optional[RunnableConfig] = None) -> str:
    """Initialize the database for feedback storage with enhanced config support"""
    try:
        init_database()
        
        # Access config parameters if available
        if config and config.get("configurable", {}).get("debug_mode"):
            return "Database initialized successfully (DEBUG MODE: ON)"
        
        return "Database initialized successfully."
    except Exception as e:
        return f"Database initialization failed: {e}"

@tool
async def store_supervisor_feedback_enhanced(
    task: str,
    suggested_agent: str,
    user_response: str,
    config: Optional[RunnableConfig] = None
) -> str:
    """Store supervisor decision feedback with enhanced config support"""
    try:
        store_supervisor_feedback(task, suggested_agent, user_response)
        
        # Access additional config parameters
        if config:
            session_id = config.get("configurable", {}).get("thread_id", "unknown")
            debug_mode = config.get("configurable", {}).get("debug_mode", False)
            
            result = "Supervisor feedback stored successfully."
            if debug_mode:
                result += f" [Session: {session_id}]"
            
            return result
        
        return "Supervisor feedback stored successfully."
    except Exception as e:
        return f"Failed to store supervisor feedback: {e}"

@tool
async def fetch_supervisor_feedback_enhanced(
    top_limit: int,
    config: Optional[RunnableConfig] = None
) -> List[str]:
    """Fetch top N supervisor feedback entries with enhanced config support"""
    try:
        feedback = get_supervisor_history(top_limit)
        
        if feedback:
            # Format tuples as strings for easier parsing
            formatted_feedback = [f"{task}|{agent}|{response}|{timestamp}"
                                  for task, agent, response, timestamp in feedback]
            
            # Access config for additional filtering or formatting
            if config:
                configurable = config.get("configurable", {})
                include_metadata = configurable.get("include_metadata", False)
                
                if include_metadata:
                    # Add metadata to each feedback entry
                    session_id = configurable.get("thread_id", "unknown")
                    formatted_feedback = [f"{entry}|session:{session_id}"
                                          for entry in formatted_feedback]
            
            return formatted_feedback
        
        return ["No supervisor feedback found."]
        
    except Exception as e:
        return [f"Error fetching supervisor feedback: {e}"]