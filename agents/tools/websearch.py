from langchain_core.tools import tool
from agents.utils.config import Settings
from langchain_community.tools.tavily_search import TavilySearchResults


@tool("websearch", return_direct=False)
def websearch(query: str) -> str:
    """Searches the internet using Tavily."""
    TAVILY_API_KEY = Settings().TAVILY_API_KEY
    search_tool = TavilySearchResults(api_key=TAVILY_API_KEY, max_results=5)

    print("User input ##########:", query)
    results = search_tool.invoke(query)

    if isinstance(results, list) and all(
        isinstance(result, dict) for result in results
    ):
        formatted_results = ""
        references = []
        for i, result in enumerate(results):
            title = result.get("title", "No Title")
            url = result.get("url", "No URL")
            snippet = result.get("snippet", "No Snippet")
            formatted_results += f"{i+1}. {title}\n{snippet} [^{i+1}]\n\n"
            references.append(f"[^{i+1}]: [{title}]({url})")

        references_section = "\n**References:**\n" + "\n".join(references)
        return formatted_results + references_section

    else:
        return (
            "Unexpected result format. Please check the Tavily API response structure."
        )
