import requests
from typing import Optional, Dict, Any
from langchain_core.tools import BaseTool, StructuredTool, tool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)

from typing import Optional, Dict, Any, Union

class WeatherInput(BaseModel):
    latitude: Union[float, str] = Field(..., description="Latitude of the location")
    longitude: Union[float, str] = Field(..., description="Longitude of the location")

def get_current_weather(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch current weather for a given location."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,weather_code,wind_speed_10m",
        "timezone": "auto"
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("current", {})
    except Exception as e:
        logger.error(f"Error fetching current weather: {e}")
        return {"error": str(e)}

def get_weather_forecast(latitude: float, longitude: float) -> Dict[str, Any]:
    """Fetch 5-day weather forecast for a given location."""
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "timezone": "auto",
        "forecast_days": 5
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        return data.get("daily", {})
    except Exception as e:
        logger.error(f"Error fetching weather forecast: {e}")
        return {"error": str(e)}

@tool("weather_tool", args_schema=WeatherInput)
def weather_tool(latitude: Union[float, str], longitude: Union[float, str]) -> str:
    """
    Get current weather and 5-day forecast for a location. 
    Requires latitude and longitude.
    """
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except ValueError:
        return "Error: Latitude and Longitude must be valid numbers."
        
    current = get_current_weather(latitude, longitude)
    forecast = get_weather_forecast(latitude, longitude)
    
    return f"Current Weather: {current}\nForecast: {forecast}"
