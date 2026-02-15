from langchain_community.tools import DuckDuckGoSearchResults
from langchain.tools import tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

class HotelSearchInput(BaseModel):
    city: str = Field(..., description="City to search hotels in")
    budget: str = Field("medium", description="Budget level (low, medium, high)")

@tool("hotel_search_tool", args_schema=HotelSearchInput)
def hotel_search_tool(city: str, budget: str = "medium") -> str:
    """
    Search for hotels using DuckDuckGo.
    Useful for finding top rated hotels in a city.
    """
    search = DuckDuckGoSearchResults()
    # Explicitly asking for hotels in the specific budget range
    query = f"hotels in {city} with price around {budget} booking reviews"
    import ast
    try:
        # DDGS run() returns a string representation of a list of dicts. 
        # We need to parse it to format it nicely.
        # It usually looks like "[{'snippet': '...', 'title': '...', 'link': '...'}, ...]"
        raw_results = search.run(query)
        
        # Log raw for debugging
        logger.info(f"Hotel Search Query: {query}")
        
        parsed_results = []
        try:
             # Attempt to parse the stringified list
            parsed_results = ast.literal_eval(raw_results)
        except:
            # Fallback if ast fails (sometimes DDGS returns just text)
            return f"Hotel text results: {raw_results}"

        # Format the top 5 results
        formatted_output = "Top Hotel Results:\n"
        for i, res in enumerate(parsed_results[:5]):
            title = res.get('title', 'Unknown')
            link = res.get('link', '#')
            snippet = res.get('snippet', 'No details')
            formatted_output += f"{i+1}. {title}\n   Link: {link}\n   Details: {snippet}\n\n"
            
        logger.info(f"Formatted Hotel Results: {formatted_output[:200]}...")
        return formatted_output
        
    except Exception as e:
        logger.error(f"Hotel search error: {e}")
        return f"Error searching for hotels: {e}"
