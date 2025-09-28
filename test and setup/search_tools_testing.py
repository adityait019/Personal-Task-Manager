from langchain_community.tools import DuckDuckGoSearchRun

# Initialize the DuckDuckGo search tool
search = DuckDuckGoSearchRun()

# Perform a search query
query = "Latest Python libraries for data science"
results = search.run(query)

# Display the resultsE
print("Search Results:")
print(results)
