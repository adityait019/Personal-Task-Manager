import os
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from dotenv import load_dotenv
load_dotenv()

# Tools for agents
# @tool
# def web_search(query: str) -> str:
#     """Mock web search tool - replace with real implementation"""
#     return f"Search results for '{query}': Found local venues, online guides, trending ideas, and best practices."

@tool
def web_search(query: str) -> str:
    """Perform a web search using DuckDuckGo"""
    search = DuckDuckGoSearchRun()
    results = search.run(query)
    return results




