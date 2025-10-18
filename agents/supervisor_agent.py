from agents.base_agent import TaskManagerState
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig
import os
from google import genai
from dotenv import load_dotenv

# Import tools
from tools.database_tools import (
    fetch_supervisor_feedback_enhanced,
    store_supervisor_feedback_enhanced
)
from tools.web_search_tools import web_search_enhanced
from tools.cost_calculator_tools import calculate_costs

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("GEMINI_MODEL")

def supervisor_agent(state: TaskManagerState) -> TaskManagerState:
    """Basic supervisor agent for compatibility"""
    task = state.task_description
    
    # Get historical feedback for learning
    learning_context = ""
    try:
        from tools.database_tools import fetch_supervisor_feedback
        history_result = fetch_supervisor_feedback.invoke({"top_limit": 5})
        
        if isinstance(history_result, list) and history_result[0] != "No supervisor feedback found.":
            learning_context = "\nRecent decisions and outcomes:\n"
            for record_str in history_result:
                try:
                    parts = record_str.split("|")
                    if len(parts) >= 3:
                        user_task, suggested_agent, user_response = parts[:3]
                        status = "✅ Approved" if user_response.lower() == "yes" else "❌ Rejected"
                        snippet = user_task[:50].replace("\n", " ") + ("..." if len(user_task) > 50 else "")
                        learning_context += f"- '{snippet}' → {suggested_agent} → {status}\n"
                except:
                    continue
        else:
            learning_context = "\n📝 No previous decisions found - making first-time decision."
                
    except Exception as e:
        learning_context = "\n⚠️ Could not load decision history."

    # Build supervisor prompt
    supervisor_prompt = f"""
You are an intelligent task supervisor managing 3 specialized agents:

🔍 **research_agent**: Expert at finding information, venues, resources, and ideas
   - Best for: venue research, option discovery, information gathering, comparisons

📋 **planning_agent**: Expert at creating step-by-step plans and organizing tasks
   - Best for: itinerary creation, scheduling, workflow planning, task organization

💰 **budget_agent**: Expert at cost estimation and financial planning
   - Best for: budget calculations, cost breakdowns, financial analysis, pricing

**Task to handle:** "{task}"
{learning_context}

**Analysis Guidelines:**
- Look for keywords that indicate the primary need: information, organization, or cost
- Consider what the user wants most: research/discovery, planning/organization, or budget/costs
- Learn from previous approval/rejection patterns shown above
- Choose the agent whose expertise best matches the core request

**Decision:** Based on the task and your learning from previous decisions, which ONE agent should handle this?

Respond with ONLY the agent name: research_agent, planning_agent, or budget_agent
"""

    # Invoke Gemini model for decision
    try:
        response = client.models.generate_content(
            model=str(model_name),
            contents=supervisor_prompt
        ).text or ""
        
    except Exception as e:
        print(f"❌ Error calling Gemini model: {e}")
        response = "planning_agent"  # Safe fallback

    # Normalize and validate agent selection
    valid_agents = ["research_agent", "planning_agent", "budget_agent"]
    selected_agent = "planning_agent"  # Default fallback
    
    response_lower = response.lower().strip()
    for agent in valid_agents:
        if agent in response_lower:
            selected_agent = agent
            break

    # Store supervisor decision for future learning
    try:
        from tools.database_tools import store_supervisor_feedback_tool
        store_result = store_supervisor_feedback_tool.invoke({
            "task": task,
            "suggested_agent": selected_agent,
            "user_response": "pending"
        })
    except Exception as e:
        print(f"❌ Error storing supervisor feedback: {e}")

    # Create response message
    agent_descriptions = {
        "research_agent": "🔍 **Research Agent** - I'll help you find and compare information, venues, and options",
        "planning_agent": "📋 **Planning Agent** - I'll help you organize and create step-by-step plans",
        "budget_agent": "💰 **Budget Agent** - I'll help you with cost estimation and financial planning"
    }
    
    selected_description = agent_descriptions.get(selected_agent, selected_agent)

    # Update state with selection and response
    return TaskManagerState(
        **state.model_dump(),
        selected_agent=selected_agent,
        agent_response=f"Analysis complete. Selected: {selected_agent}",
        messages=state.messages + [
            AIMessage(content=f"""🎯 **Supervisor Decision**

{selected_description}

**Task:** {task}

**My Analysis:** {response.strip()}

The selected agent will now handle your request. Please confirm if you'd like to proceed with this selection.""")
        ]
    )

# Enhanced version for async operationsthis 
from typing import Optional

async def supervisor_agent_enhanced(
    state: TaskManagerState,
    config: Optional[RunnableConfig] = None
) -> TaskManagerState:
    """
    Enhanced supervisor agent with RunnableConfig access for better configuration and tracing
    """
    task = state.task_description
    
    # Access config parameters for customization
    configurable = {}
    if config:
        configurable = config.get("configurable", {})
        session_id = configurable.get("thread_id", "unknown")
        debug_mode = configurable.get("debug_mode", False)
        learning_enabled = configurable.get("learning_enabled", True)
        
        if debug_mode:
            print(f"🔍 DEBUG: Supervisor analyzing task in session {session_id}")

    # Get historical feedback for learning (if enabled)
    learning_context = ""
    if configurable.get("learning_enabled", True):
        try:
            history_result = await fetch_supervisor_feedback_enhanced.ainvoke(
                {"top_limit": 5},
                config=config
            )
            
            if isinstance(history_result, list) and history_result[0] != "No supervisor feedback found.":
                learning_context = "\nRecent decisions and outcomes:\n"
                for record_str in history_result:
                    try:
                        parts = record_str.split("|")
                        if len(parts) >= 3:
                            user_task, suggested_agent, user_response = parts[:3]
                            status = "✅ Approved" if user_response.lower() == "yes" else "❌ Rejected"
                            snippet = user_task[:50].replace("\n", " ") + ("..." if len(user_task) > 50 else "")
                            learning_context += f"- '{snippet}' → {suggested_agent} → {status}\n"
                    except:
                        continue
            else:
                learning_context = "\n📝 No previous decisions found - making first-time decision."
                
        except Exception as e:
            if configurable.get("debug_mode", False):
                print(f"❌ Error fetching supervisor history: {e}")
            learning_context = "\n⚠️ Could not load decision history."

    # Build enhanced supervisor prompt (same as basic version)
    supervisor_prompt = f"""
You are an intelligent task supervisor managing 3 specialized agents:

🔍 **research_agent**: Expert at finding information, venues, resources, and ideas
   - Best for: venue research, option discovery, information gathering, comparisons

📋 **planning_agent**: Expert at creating step-by-step plans and organizing tasks
   - Best for: itinerary creation, scheduling, workflow planning, task organization

💰 **budget_agent**: Expert at cost estimation and financial planning
   - Best for: budget calculations, cost breakdowns, financial analysis, pricing

**Task to handle:** "{task}"
{learning_context}

**Analysis Guidelines:**
- Look for keywords that indicate the primary need: information, organization, or cost
- Consider what the user wants most: research/discovery, planning/organization, or budget/costs
- Learn from previous approval/rejection patterns shown above
- Choose the agent whose expertise best matches the core request

**Decision:** Based on the task and your learning from previous decisions, which ONE agent should handle this?

Respond with ONLY the agent name: research_agent, planning_agent, or budget_agent
"""

    # Invoke Gemini model for decision
    try:
        response = client.models.generate_content(
            model=str(model_name),
            contents=supervisor_prompt
        ).text or ""
        
        if configurable.get("debug_mode", False):
            print(f"🤖 Gemini response: {response}")
        
    except Exception as e:
        if configurable.get("debug_mode", False):
            print(f"❌ Error calling Gemini model: {e}")
        response = "planning_agent"  # Safe fallback

    # Normalize and validate agent selection
    valid_agents = ["research_agent", "planning_agent", "budget_agent"]
    selected_agent = "planning_agent"  # Default fallback
    
    response_lower = response.lower().strip()
    for agent in valid_agents:
        if agent in response_lower:
            selected_agent = agent
            break

    # Store supervisor decision using enhanced tool with config
    if configurable.get("learning_enabled", True):
        try:
            store_result = await store_supervisor_feedback_enhanced.ainvoke({
                "task": task,
                "suggested_agent": selected_agent,
                "user_response": "pending"
            }, config=config)
            
            if configurable.get("debug_mode", False):
                print(f"✅ {store_result}")
        except Exception as e:
            if configurable.get("debug_mode", False):
                print(f"❌ Error storing supervisor feedback: {e}")

    # Create enhanced response message with config-aware features
    agent_descriptions = {
        "research_agent": "🔍 **Research Agent** - I'll help you find and compare information, venues, and options",
        "planning_agent": "📋 **Planning Agent** - I'll help you organize and create step-by-step plans",
        "budget_agent": "💰 **Budget Agent** - I'll help you with cost estimation and financial planning"
    }
    
    selected_description = agent_descriptions.get(selected_agent, selected_agent)
    
    # Add config-specific information to response
    response_content = f"""🎯 **Supervisor Decision**

{selected_description}

**Task:** {task}

**My Analysis:** {response.strip()}

The selected agent will now handle your request. Please confirm if you'd like to proceed with this selection."""

    # Add debug info if enabled
    if configurable.get("debug_mode", False):
        session_id = configurable.get("thread_id", "unknown")
        response_content += f"\n\n🔍 **Debug Info:** Session {session_id}"

    # Update state with enhanced response
    return TaskManagerState(
        **state.model_dump(),
        selected_agent=selected_agent,
        agent_response=f"Analysis complete. Selected: {selected_agent}",
        messages=state.messages + [AIMessage(content=response_content)]
    )

def update_supervisor_feedback(task: str, suggested_agent: str, user_response: str) -> str:
    """Helper function to update supervisor feedback after user confirmation"""
    try:
        from tools.database_tools import store_supervisor_feedback_tool
        result = store_supervisor_feedback_tool.invoke({
            "task": task,
            "suggested_agent": suggested_agent,
            "user_response": user_response
        })
        status = "approved" if user_response.lower() == "yes" else "rejected"
        return f"✅ Supervisor feedback updated: {suggested_agent} was {status} for this task"
    except Exception as e:
        return f"❌ Error updating supervisor feedback: {e}"

async def update_supervisor_feedback_enhanced(
    task: str,
    suggested_agent: str,
    user_response: str,
    config: Optional[RunnableConfig] = None
) -> str:
    """Enhanced supervisor feedback update with config support"""
    try:
        result = await store_supervisor_feedback_enhanced.ainvoke({
            "task": task,
            "suggested_agent": suggested_agent,
            "user_response": user_response
        }, config=config)
        
        status = "approved" if user_response.lower() == "yes" else "rejected"
        return f"✅ Supervisor feedback updated: {suggested_agent} was {status} for this task"
    except Exception as e:
        return f"❌ Error updating supervisor feedback: {e}"