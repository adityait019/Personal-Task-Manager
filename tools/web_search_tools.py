"""Web search tools using DuckDuckGo."""

import os
from typing import Optional
from langchain_core.tools import tool
from langchain_core.runnables import RunnableConfig
from langchain_community.tools import DuckDuckGoSearchRun
from dotenv import load_dotenv

load_dotenv()

@tool
def web_search(query: str) -> str:
    """Perform a web search using DuckDuckGo"""
    try:
        search = DuckDuckGoSearchRun()
        results = search.run(query)
        return results
    except Exception as e:
        return f"Web search failed: {e}"

@tool
async def web_search_enhanced(
    query: str,
    # config: RunnableConfig = None
    config: Optional[RunnableConfig] = None
) -> str:
    """Perform a web search using DuckDuckGo with enhanced config support"""
    try:
        search = DuckDuckGoSearchRun()
        
        # Access config parameters for search customization
        if config:
            configurable = config.get("configurable", {})
            search_region = configurable.get("search_region", "en-us")
            
            # Customize search based on config
            if search_region != "en-us":
                query = f"{query} region:{search_region}"
        
        results = search.run(query)
        
        # Add metadata if requested
        if config and config.get("configurable", {}).get("include_search_metadata", False):
            session_id = config.get("configurable", {}).get("thread_id", "unknown")
            results = f"[Search Session: {session_id}]\n{results}"
        
        return results
        
    except Exception as e:
        return f"Web search failed: {e}"