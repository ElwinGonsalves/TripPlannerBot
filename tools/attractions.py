from langchain_community.tools import DuckDuckGoSearchResults
from langchain.tools import tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

class AttractionsInput(BaseModel):
    city: str = Field(..., description="City to search attractions in")

@tool("attractions_tool", args_schema=AttractionsInput)
def attractions_tool(city: str) -> str:
    """
    Search for top tourist attractions and places to visit near a city
    within a 50km radius. Useful for itinerary planning.
    """
    search = DuckDuckGoSearchResults()
    # Construct a query that implies "near" and "radius" to get relevant listicles or maps
    query = f"top tourist attractions places to visit near {city} within 50km radius"
    import ast
    try:
        raw_results = search.run(query)
        logger.info(f"Attractions Search Query: {query}")
        
        parsed_results = []
        try:
            parsed_results = ast.literal_eval(raw_results)
        except:
            return f"Attractions text results: {raw_results}"
            
        formatted_output = "Top Attractions:\n"
        for i, res in enumerate(parsed_results[:5]):
            title = res.get('title', 'Unknown')
            link = res.get('link', '#')
            snippet = res.get('snippet', 'No details')
            formatted_output += f"{i+1}. {title}\n   Link: {link}\n   Details: {snippet}\n\n"
            
        logger.info(f"Formatted Attractions Results: {formatted_output[:200]}...")
        return formatted_output
        
    except Exception as e:
        logger.error(f"Attractions search error: {e}")
        return f"Error searching for attractions: {e}"
