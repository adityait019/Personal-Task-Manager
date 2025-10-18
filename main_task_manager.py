import os
from datetime import datetime
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver

# Import agents
from agents.base_agent import TaskManagerState
from agents.supervisor_agent import (
    supervisor_agent,
    update_supervisor_feedback
)
from agents.research_agent import research_agent
from agents.planning_agent import planning_agent
from agents.budget_agent import budget_agent

# Import database functions
from database.database_implementation import (
    init_database,
    store_supervisor_feedback,
    store_agent_feedback
)

load_dotenv()

def approval_node(state: TaskManagerState) -> TaskManagerState:
    """Human approval node - asks user to confirm supervisor's agent selection"""
    task = state.task_description
    selected = state.selected_agent
    
    print("\n" + "="*60)
    print("🤖 SUPERVISOR RECOMMENDATION")
    print("="*60)
    print(f"📝 Your Task: {task}")
    print(f"🎯 Suggested Agent: {selected}")
    
    agent_descriptions = {
        "research_agent": "Will research information, find venues and resources",
        "planning_agent": "Will create a detailed step-by-step plan",
        "budget_agent": "Will estimate costs and provide budget options"
    }
    
    print(f"📖 What this agent does: {agent_descriptions.get(selected, 'Unknown agent')}")
    print("="*60)
    
    approval = input("✋ Should I proceed with this agent? (yes/no): ").strip().lower()
    
    # Update the supervisor feedback with actual user response
    try:
        result = update_supervisor_feedback(task, selected, approval)
        print(result)
    except Exception as e:
        print(f"❌ Error recording supervisor feedback: {e}")
    
    if approval != "yes":
        print("❌ Task cancelled by user.")
    
    return TaskManagerState(
        **state.model_dump(),
        user_approval=approval
    )

def feedback_node(state: TaskManagerState) -> TaskManagerState:
    """Collect user feedback on agent performance"""
    response = state.agent_response
    agent = state.selected_agent
    task = state.task_description
    
    print("\n" + "="*60)
    print("📝 AGENT RESPONSE")
    print("="*60)
    print(response)
    print("="*60)
    
    print("\n📊 FEEDBACK TIME!")
    rating = input("Rate this response (1-5 stars): ").strip()
    comments = input("Any specific feedback? (optional): ").strip()
    
    # Convert rating to integer, default to 3 if invalid
    try:
        rating_int = int(rating)
        if rating_int < 1 or rating_int > 5:
            rating_int = 3
    except ValueError:
        rating_int = 3
    
    # Store feedback for learning
    try:
        store_agent_feedback(agent, task, response, rating_int, comments)
        print(f"✅ Thank you! Feedback recorded for {agent}")
    except Exception as e:
        print(f"❌ Error storing feedback: {e}")
    
    return TaskManagerState(
        **state.model_dump(),
        user_feedback=f"Rating: {rating_int}/5, Comments: {comments}"
    )

def route_after_approval(state: TaskManagerState) -> str:
    """Route to the selected agent or end if not approved"""
    if state.user_approval == "yes":
        return state.selected_agent
    else:
        return END

def create_task_manager():
    """Create the complete task manager system with LangGraph workflow"""
    
    # Initialize database
    try:
        init_database()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
    
    # Create the workflow
    workflow = StateGraph(TaskManagerState)
    
    # Add all nodes
    workflow.add_node("supervisor", supervisor_agent)
    workflow.add_node("approval", approval_node)
    workflow.add_node("research_agent", research_agent)
    workflow.add_node("planning_agent", planning_agent)
    workflow.add_node("budget_agent", budget_agent)
    workflow.add_node("feedback", feedback_node)
    
    # Define the workflow edges
    workflow.add_edge(START, "supervisor")
    workflow.add_edge("supervisor", "approval")
    
    # Conditional routing after approval - FIXED SYNTAX
    workflow.add_conditional_edges(
        "approval",
        route_after_approval,
        {
            "research_agent": "research_agent",
            "planning_agent": "planning_agent", 
            "budget_agent": "budget_agent",
            END: END
        }
    )
    
    # All agents flow to feedback collection
    workflow.add_edge("research_agent", "feedback")
    workflow.add_edge("planning_agent", "feedback")
    workflow.add_edge("budget_agent", "feedback")
    workflow.add_edge("feedback", END)
    
    # Add checkpointer for conversation persistence
    try:
        with SqliteSaver.from_conn_string("task_manager_checkpoints.db") as checkpointer:
            print("✅ SQLite checkpointer initialized")
            # Compile the graph with checkpointer
            return workflow.compile(checkpointer=checkpointer)
    except Exception as e:
        print(f"❌ Checkpointer initialization error: {e}")
        # Compile without checkpointer if there's an error
        return workflow.compile()

def display_welcome():
    """Display welcome message and instructions"""
    print("\n" + "="*80)
    print("🚀 PERSONAL TASK MANAGER - MULTI-AGENT SYSTEM")
    print("Built with LangGraph + Google Gemini API")
    print("="*80)
    print("\n🎯 Available Agents:")
    print("   🔍 Research Agent - Finds information, venues, and resources")
    print("   📋 Planning Agent - Creates detailed step-by-step plans")
    print("   💰 Budget Agent - Provides cost estimates and financial planning")
    print("\n🤖 The Supervisor will analyze your task and recommend the best agent!")
    print("="*80)

def display_examples():
    """Display example tasks"""
    print("\n💭 What task would you like help with?")
    print("\n📋 Examples:")
    print("   • Plan a birthday party for my friend")
    print("   • Research the best laptop for programming under $1500")
    print("   • Organize a team building event for 20 people")
    print("   • Find wedding venues in Mumbai with budget under 5 lakhs")
    print("   • Create a workout plan for beginners")
    print("\n   (or type 'quit' to exit)")

def main():
    """Main function to run the task manager"""
    
    # Display welcome message
    display_welcome()
    
    # Check for API key
    if not os.getenv("GEMINI_API_KEY"):
        print("\n❌ GEMINI_API_KEY not found!")
        print("   Please set your environment variable:")
        print("   export GEMINI_API_KEY='your-api-key-here'")
        return
    
    # Create the system
    try:
        app = create_task_manager()
        print("✅ Task Manager system initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize system: {e}")
        return
    
    # Generate a unique session ID
    import uuid
    session_id = str(uuid.uuid4())
    
    # Configuration for the session
    config = RunnableConfig(
        configurable={
            "thread_id": session_id
        }
    )
    
    print(f"📱 Session ID: {session_id}")
    
    # Interactive loop
    task_count = 0
    while True:
        display_examples()
        
        user_input = input("\n🎯 Your task: ").strip()
        
        if user_input.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Thanks for using the Personal Task Manager!")
            print(f"📊 Tasks completed this session: {task_count}")
            break
        
        if not user_input:
            print("❌ Please enter a task description or 'quit' to exit.")
            continue
        
        task_count += 1
        print(f"\n🔄 Processing Task #{task_count}...")
        print("-" * 60)
        
        try:
            # Create initial state
            initial_state = TaskManagerState(
                task_description=user_input,
                selected_agent="",
                user_approval="",
                agent_response="",
                user_feedback="",
                messages=[HumanMessage(content=user_input)]
            )
            
            # Run the multi-agent system
            result = app.invoke(initial_state, config)
            
            # Display completion message
            if result.get("user_approval") == "yes":
                print("\n✨ Task completed successfully!")
                print("📈 The system learned from your feedback and will improve future recommendations.")
            else:
                print("\n⏹️ Task was cancelled at your request.")
            
            print("\n" + "="*80)
            
        except KeyboardInterrupt:
            print("\n\n⏸️ Task interrupted by user")
            print("You can continue with a new task or type 'quit' to exit.")
            continue
            
        except Exception as e:
            print(f"\n❌ An error occurred while processing your task:")
            print(f"   {str(e)}")
            print(f"   Error type: {type(e).__name__}")
            
            # More detailed error info for debugging
            import traceback
            print(f"\n🔍 Full error traceback:")
            traceback.print_exc()
            
            print("\n🔄 Please try again with a different task or check your configuration.")
            continue

def test_system():
    """Test function to verify the system works"""
    print("🧪 Testing Task Manager System...")
    
    try:
        app = create_task_manager()
        
        test_state = TaskManagerState(
            task_description="Find the best restaurants in New York for a romantic dinner",
            messages=[HumanMessage(content="Find the best restaurants in New York")]
        )
        
        # Test just the supervisor
        supervisor_result = supervisor_agent(test_state)
        print(f"✅ Supervisor selected: {supervisor_result.selected_agent}")
        
        print("🎉 System test passed!")
        return True
        
    except Exception as e:
        print(f"❌ System test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    # Run test first
    if test_system():
        print("\n" + "="*50)
        main()
    else:
        print("❌ Please fix the errors above before running the system.")