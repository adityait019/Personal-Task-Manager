from agents.base_agent import TaskManagerState
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig
from typing import Optional
import os
from google import genai
from dotenv import load_dotenv
from typing import Optional

# Import cost calculator tools
from tools.cost_calculator_tools import (
    calculate_costs,
    calculate_costs_detailed,
    calculate_costs_with_discount
)

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("GEMINI_MODEL")

def budget_agent(state: TaskManagerState, config: Optional[RunnableConfig] = None) -> TaskManagerState:
    """Budget agent with RunnableConfig support for enhanced customization"""
    task = state.task_description
    
    # Access config parameters for customization
    configurable = {}
    if config:
        configurable = config.get("configurable", {})
        session_id = configurable.get("thread_id", "unknown")
        debug_mode = configurable.get("debug_mode", False)
        user_location = configurable.get("user_location", "")
        
        if debug_mode:
            print(f"🔍 DEBUG: Budget agent analyzing task in session {session_id}")

    # First, use Gemini to analyze the task and extract budget components
    analysis_prompt = f"""
Analyze this task for budget planning: "{task}"

Extract and identify:
1. Main items/services needed
2. Quantities (if mentioned or reasonable estimates)
3. Budget categories (venue, food, decoration, etc.)
4. Any cost constraints mentioned

Provide a structured analysis for budget calculation.
"""

    # Add location context if available
    if configurable.get("user_location"):
        analysis_prompt += f"\n\nConsider pricing for location: {configurable['user_location']}"

    try:
        analysis = client.models.generate_content(
            model=str(model_name), contents=analysis_prompt
        ).text
        
        if configurable.get("debug_mode", False):
            print(f"🔍 Budget Analysis: {analysis}")
    except Exception as e:
        analysis = f"Analysis error: {e}"
        if configurable.get("debug_mode", False):
            print(f"❌ Error in budget analysis: {e}")

    # Use cost calculator tools for actual calculations
    cost_estimates = []

    try:
        # 1. Get basic cost estimates using the simple tool
        basic_costs = calculate_costs.invoke({"items": task})
        cost_estimates.append(f"📊 **Basic Estimates:**\n{basic_costs}")

        # 2. Get custom price catalog from config if available
        custom_prices = configurable.get("price_catalog", {
            "venue": 15000,
            "catering": 800,
            "decoration": 5000,
            "photography": 25000,
            "music": 8000
        })

        # 3. If we can extract specific items, use detailed calculation
        if any(word in task.lower() for word in ['wedding', 'party', 'event']):
            # Sample items for demonstration
            sample_items = {
                "venue": 1,
                "catering": 50,  # per person
                "decoration": 1,
                "photography": 1
            }

            detailed_costs = calculate_costs_detailed.invoke({
                "item_counts": sample_items,
                "price_catalog": custom_prices
            })
            cost_estimates.append(f"📋 **Detailed Breakdown:**\n{detailed_costs}")

            # 4. Calculate with discount - get thresholds from config
            discount_threshold = configurable.get("discount_threshold", 40000.0)
            discount_rate = configurable.get("discount_rate", 0.1)

            discounted_costs = calculate_costs_with_discount.invoke({
                "item_counts": sample_items,
                "price_catalog": custom_prices,
                "discount_threshold": discount_threshold,
                "discount_rate": discount_rate
            })
            cost_estimates.append(f"💰 **With Volume Discount:**\n{discounted_costs}")

    except Exception as e:
        cost_estimates.append(f"❌ Calculation error: {e}")
        if configurable.get("debug_mode", False):
            print(f"❌ Error in cost calculations: {e}")

    # Combine AI analysis with tool-based calculations
    budget_prompt = f"""
Based on the task: "{task}"

Analysis: {analysis}

Tool-based Calculations:
{chr(10).join(cost_estimates)}

Now provide a comprehensive budget breakdown with:

💰 **BUDGET BREAKDOWN:**

🟢 **BUDGET OPTION** ($X-Y):
- List specific items and costs
- Focus on essential items only

🟡 **STANDARD OPTION** ($X-Y):
- Enhanced features and services
- Good balance of quality and cost

🔴 **PREMIUM OPTION** ($X-Y):
- High-end options and luxury features
- Best quality available

💡 **Money-Saving Tips:**
- Practical advice to reduce costs
- Alternative options

📝 **Budget Planning Notes:**
- Important considerations
- Hidden costs to watch for
"""

    # Add location-specific advice if available
    if configurable.get("user_location"):
        budget_prompt += f"\n\nProvide location-specific advice for {configurable['user_location']}"

    try:
        response = client.models.generate_content(
            model=str(model_name), contents=budget_prompt
        ).text
    except Exception as e:
        response = f"Error generating budget response: {e}\n\nTool Results:\n{chr(10).join(cost_estimates)}"
        if configurable.get("debug_mode", False):
            print(f"❌ Error generating final response: {e}")

    # Add config-specific information to response
    response_content = f"💰 Budget Agent: {response}"
    
    # Add debug info if enabled
    if configurable.get("debug_mode", False):
        session_id = configurable.get("thread_id", "unknown")
        response_content += f"\n\n🔍 **Debug Info:** Session {session_id}, Location: {configurable.get('user_location', 'N/A')}"

    return TaskManagerState(
        **state.model_dump(),
        agent_response=response if response else "Unable to generate budget analysis",
        messages=state.messages + [AIMessage(content=response_content)]
    )

async def budget_agent_enhanced(
    state: TaskManagerState, 
    config: Optional[RunnableConfig] = None
) -> TaskManagerState:
    """Async version of budget agent with enhanced RunnableConfig support"""
    
    # This would be the async version if needed
    # For now, just call the sync version
    return budget_agent(state, config)

def budget_agent_with_custom_prices(
    state: TaskManagerState, 
    price_catalog: Optional[dict] = None,
    config: Optional[RunnableConfig] = None
) -> TaskManagerState:
    """Budget agent that accepts custom pricing data and config"""
    
    if price_catalog is None:
        price_catalog = {
            "venue_small": 10000,
            "venue_medium": 20000,
            "venue_large": 35000,
            "catering_basic": 500,
            "catering_premium": 1200,
            "decoration_simple": 3000,
            "decoration_elaborate": 8000,
            "photography_basic": 15000,
            "photography_professional": 30000,
            "music_dj": 5000,
            "music_live_band": 15000
        }

    # Merge custom prices into config
    if config is None:
        config = {"configurable": {}}
    # Ensure config is a dict and has 'configurable' key
    if not isinstance(config, dict):
        config = {"configurable": {}}
    if "configurable" not in config or not isinstance(config["configurable"], dict):
        config["configurable"] = {}
    config["configurable"]["price_catalog"] = price_catalog
    return budget_agent(state, config)

def extract_budget_items(task_description: str, config: Optional[RunnableConfig] = None) -> dict:
    """Extract potential budget items from task description with config support"""
    
    items = {}
    task_lower = task_description.lower()

    # Access config for custom item detection
    configurable = config.get("configurable", {}) if config else {}
    user_location = configurable.get("user_location", "")

    # Event type detection with location awareness
    if any(word in task_lower for word in ['wedding', 'marriage']):
        items.update({
            "venue": 1,
            "catering": 100,  # estimate guest count
            "decoration": 1,
            "photography": 1,
            "music": 1
        })
        
        # Add location-specific items
        if "mumbai" in user_location.lower():
            items["mandap_rental"] = 1
        elif "delhi" in user_location.lower():
            items["tent_rental"] = 1
            
    elif any(word in task_lower for word in ['party', 'celebration']):
        items.update({
            "venue": 1,
            "catering": 50,
            "decoration": 1,
            "music": 1
        })
    elif any(word in task_lower for word in ['conference', 'meeting']):
        items.update({
            "venue": 1,
            "catering": 30,
            "av_equipment": 1
        })

    return items

# Test function for the enhanced budget agent
def test_budget_agent_enhanced():
    """Test the enhanced budget agent with config"""
    
    test_state = TaskManagerState(
        task_description="Plan a wedding for 100 guests in Mumbai with budget of 3 lakhs",
        selected_agent="budget_agent",
        messages=[]
    )

    # Test with config
    test_config = {
        "configurable": {
            "thread_id": "test-session-123",
            "debug_mode": True,
            "user_location": "Mumbai, India",
            "discount_threshold": 30000.0,
            "discount_rate": 0.15
        }
    }

    result = budget_agent(test_state, test_config)  # type: ignore
    print("🧪 Enhanced Budget Agent Test:")
    print(f"Response: {result.agent_response}")
    return result

if __name__ == "__main__":
    test_budget_agent_enhanced()