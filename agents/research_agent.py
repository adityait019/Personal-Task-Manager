from agents.base_agent import TaskManagerState
from langchain_core.messages import HumanMessage, AIMessage
import os
from google import genai
from dotenv import load_dotenv
load_dotenv()
client=genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
model_name=os.getenv("GEMINI_MODEL")


def research_agent(state: TaskManagerState) -> TaskManagerState:
    task = state.task_description
    research_prompt = f"""
    You are a research specialist. For the task: "{task}"
    Provide:
    1. Key information to research
    2. Relevant resources or venues
    3. Current trends or best practices
    4. Important considerations
    Keep it practical and helpful.
    """
    response = client.models.generate_content(
        model=str(model_name), contents=research_prompt
    ).text

    return TaskManagerState(
        **state.model_dump(),
        agent_response=response if response is not None else "",
        messages=state.messages + [AIMessage(content=f"Research Agent: {response}")]
    )

"""
class TaskManagerState(BaseModel):
    task_description: str = ""
    selected_agent: str = ""
    user_approval: str = ""
    agent_response: str = ""
    user_feedback: str = ""
    messages: Annotated[List[BaseMessage], add_messages] = Field(default_factory=list)

"""