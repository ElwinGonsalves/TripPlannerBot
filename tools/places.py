import requests
from typing import Optional, Dict, Any
from langchain.tools import tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

class PlacesInput(BaseModel):
    query: str = Field(..., description="Name of the place or city to search for (e.g. Eiffel Tower, Paris)")

def get_coordinates_osm(query: str) -> Optional[Dict[str, float]]:
    """Get coordinates using OpenStreetMap Nominatim API (Free)."""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        "q": query,
        "format": "json",
        "limit": 1
    }
    headers = {
        "User-Agent": "AI_Trip_Planner_Agent/1.0"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        if data:
            return {
                "latitude": float(data[0]["lat"]),
                "longitude": float(data[0]["lon"]),
                "display_name": data[0]["display_name"]
            }
        return None
    except Exception as e:
        logger.error(f"Error fetching coordinates from OSM: {e}")
        return None

@tool("places_tool", args_schema=PlacesInput)
def places_tool(query: str) -> str:
    """
    Search for a place to get its details or coordinates using OpenStreetMap.
    Useful for finding attractions or verifying city locations.
    """
    data = get_coordinates_osm(query)
    if data:
        return f"Found {data['display_name']} at Latitude: {data['latitude']}, Longitude: {data['longitude']}"
    else:
        return f"Could not find location for {query}"
