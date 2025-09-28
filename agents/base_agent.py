from pydantic import BaseModel, Field
from typing import Annotated, List
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages

class TaskManagerState(BaseModel):
    task_description: str = ""
    selected_agent: str = ""
    user_approval: str = ""
    agent_response: str = ""
    user_feedback: str = ""
    messages: Annotated[List[BaseMessage], add_messages] = Field(default_factory=list)
