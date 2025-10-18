from agents.base_agent import TaskManagerState
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableConfig
from typing import Optional
import os
from google import genai
from dotenv import load_dotenv
from tools.web_search_tools import web_search, web_search_enhanced

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("GEMINI_MODEL")

def research_agent(state: TaskManagerState, config: Optional[RunnableConfig] = None) -> TaskManagerState:
    """
    Research agent that uses web search tool for accurate information gathering with config support
    """
    task = state.task_description

    # Access config parameters for customization
    configurable = {}
    if config:
        configurable = config.get("configurable", {})
        debug_mode = configurable.get("debug_mode", False)
        
        if debug_mode:
            print(f"🔍 DEBUG: Research agent analyzing task: {task}")

    # Perform web search tool invocation
    try:
        if config:
            # Use enhanced search with config
            search_results = web_search_enhanced.invoke({"query": task, "config": config})
        else:
            # Use basic search
            search_results = web_search.invoke({"query": task})
    except Exception as e:
        search_results = f"Error during web search: {e}"
        if configurable.get("debug_mode", False):
            print(f"❌ Web search error: {e}")

    # Build AI prompt incorporating search results
    prompt = f"""
You are a research specialist. For the following task:
"{task}"

Here are relevant search results to help:
{search_results}

Please:
1. Extract key information
2. List relevant resources or venues
3. Summarize current trends or best practices
4. Provide actionable next steps
Keep it concise and practical.
"""

    try:
        response = client.models.generate_content(
            model=str(model_name), contents=prompt
        ).text
        
        if configurable.get("debug_mode", False):
            print(f"✅ Research response generated successfully")
            
    except Exception as e:
        response = f"Error generating research response: {e}\nSearch results:\n{search_results}"
        if configurable.get("debug_mode", False):
            print(f"❌ Error generating response: {e}")

    # Add config-specific information to response
    response_content = f"🔍 Research Agent: {response}"
    
    # Add debug info if enabled
    if configurable.get("debug_mode", False):
        session_id = configurable.get("thread_id", "unknown")
        response_content += f"\n\n🔍 **Debug Info:** Session {session_id}"

    return TaskManagerState(
        **state.model_dump(),
        agent_response=response if response is not None else "Research failed.",
        messages=state.messages + [AIMessage(content=response_content)]
    )