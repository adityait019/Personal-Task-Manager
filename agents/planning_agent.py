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

async def planning_agent(state: TaskManagerState, config: Optional[RunnableConfig] = None) -> TaskManagerState:
    """
    Planning agent that uses research and web search tools for detailed plans with config support
    """
    task = state.task_description

    # Access config parameters for customization
    configurable = {}
    if config:
        configurable = config.get("configurable", {})
        debug_mode = configurable.get("debug_mode", False)
        
        if debug_mode:
            print(f"📋 DEBUG: Planning agent analyzing task: {task}")

    # Gather additional context via web search
    try:
        search_query = f"best practices {task}"
        if config:
            # Use enhanced search with config
            research_results = await web_search_enhanced.ainvoke({"query": search_query}, config=config)
        else:
            # Use basic search
            research_results = web_search.invoke({"query": search_query})
            
        if configurable.get("debug_mode", False):
            print(f"✅ Research completed for planning")
            
    except Exception as e:
        research_results = f"Error during context search: {e}"
        if configurable.get("debug_mode", False):
            print(f"❌ Research error: {e}")

    # Build AI prompt with research results
    prompt = f"""
You are a planning specialist. Create a detailed step-by-step plan for:
"{task}"

Based on best practices and context:
{research_results}

Please format as:

📋 STEP-BY-STEP PLAN:
1. First step (timing)
2. Second step (details)
3. Continue with necessary steps with timelines

Include key milestones and considerations.
"""

    # Add location context if available
    if configurable.get("user_location"):
        prompt += f"\n\nConsider planning for location: {configurable['user_location']}"

    try:
        response = client.models.generate_content(
            model=str(model_name), contents=prompt)
        response_content = response.text if response and response.text else "No response generated"
    except Exception as e:
        if configurable.get("debug_mode", False):
            print(f"❌ Model generation error: {e}")
        response_content = f"Error generating plan: {e}"

        return TaskManagerState(
            **state.model_dump(),
            agent_response=response_content,
            messages=state.messages + [AIMessage(content=response_content)]
        )

    return TaskManagerState(
        **state.model_dump(),
        agent_response=response_content,
        messages=state.messages + [AIMessage(content=response_content)]
    )
    