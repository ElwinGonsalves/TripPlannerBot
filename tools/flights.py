from langchain_community.tools import DuckDuckGoSearchResults
from langchain.tools import tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

class FlightSearchInput(BaseModel):
    origin: str = Field(..., description="Origin airport code or city")
    destination: str = Field(..., description="Destination airport code or city")
    travel_date: str = Field(..., description="Approximate travel date")

@tool("flight_search_tool", args_schema=FlightSearchInput)
def flight_search_tool(origin: str, destination: str, travel_date: str) -> str:
    """
    Search for flight options using DuckDuckGo. 
    Useful for finding current flight prices and airlines.
    """
    search = DuckDuckGoSearchResults()
    query = f"flights from {origin} to {destination} on {travel_date} price airlines"
    try:
        results = search.run(query)
        return f"Flight Search Results (summarize these for the user): {results}"
    except Exception as e:
        logger.error(f"Flight search error: {e}")
        return f"Error searching for flights: {e}"
