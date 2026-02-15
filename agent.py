import json
import logging
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage
from langgraph.prebuilt import create_react_agent
from pydantic import ValidationError

from tools.weather import weather_tool
from tools.flights import flight_search_tool
from tools.hotels import hotel_search_tool
from tools.places import places_tool, get_coordinates_osm
from tools.attractions import attractions_tool
from utils.config import Config

logger = logging.getLogger(__name__)

class TripPlannerAgent:
    def __init__(self):
        """Initialize the Trip Planner Agent."""
        try:
            self.llm = ChatGroq(
                temperature=0,
                model_name=Config.LLM_MODEL,
                api_key=Config.GROQ_API_KEY
            )
        except Exception as e:
            logger.error(f"Failed to initialize Groq LLM: {e}")
            raise

    def plan_trip(self, city: str, days: int, month: str, budget: str = "Medium") -> Dict[str, Any]:
        """
        Execute the trip planning process using a Sequential Chain approach.
        1. Fetch all data deterministically (Python).
        2. Synthesize using LLM (One-shot).
        """
        logger.info(f"Starting trip planning for: {city}")
        
        # --- STAGE 1: DATA GATHERING (Deterministic) ---
        try:
            # 1. Location & Weather
            logger.info("Fetching Location & Weather...")
            try:
                # Use the direct function to get structured data (dict) instead of the tool (string)
                coords = get_coordinates_osm(city)
                if coords:
                    lat = coords['latitude']
                    lon = coords['longitude']
                    # Pass specific arguments to weather tool
                    weather_data = weather_tool.invoke({"latitude": lat, "longitude": lon})
                else:
                    weather_data = "Location coordinates not found."
            except Exception as e:
                logger.error(f"Weather/Place tool failed: {e}")
                weather_data = "Weather data unavailable."

            # 2. Flights
            logger.info("Fetching Flights...")
            try:
                # Assume travel date is in the requested month
                # Create a generic travel date string
                travel_date_str = f"15 {month} 2026"
                flight_data = flight_search_tool.invoke({
                    "origin": "New Delhi (DEL)", 
                    "destination": city,
                    "travel_date": travel_date_str
                })
            except Exception as e:
                logger.error(f"Flight tool failed: {e}")
                flight_data = "Flight data unavailable."

            # 3. Hotels
            logger.info("Fetching Hotels...")
            try:
                hotel_data = hotel_search_tool.invoke({"city": city, "budget": budget})
            except Exception as e:
                logger.error(f"Hotel tool failed: {e}")
                hotel_data = "Hotel data unavailable."

            # 4. Attractions
            logger.info("Fetching Attractions...")
            try:
                attraction_data = attractions_tool.invoke({"city": city})
            except Exception as e:
                logger.error(f"Attractions tool failed: {e}")
                attraction_data = "Attractions data unavailable."

            logger.info("Data gathering complete. Synthesizing itinerary...")

        except Exception as e:
            logger.error(f"Critical error during data gathering: {e}")
            return {"error": f"Failed to gather trip data: {e}"}

        # --- STAGE 2: SYNTHESIS (LLM) ---
        system_prompt = f"""You are an expert AI Trip Planner.
Your goal is to synthesize the provided raw data into a structured JSON itinerary.

**USER REQUEST:**
- Destination: {city}
- Duration: {days} Days
- Month: {month}
- Budget: {budget}

**RAW DATA:**
---
[WEATHER INFO]:
{weather_data}

[FLIGHT OPTIONS]:
{flight_data}

[HOTEL OPTIONS]:
{hotel_data}

[TOP ATTRACTIONS]:
{attraction_data}
---

**INSTRUCTIONS:**
1.  **Analyze** the raw data above.
2.  **Select** the best flight and 3 recommended hotels from the data.
3.  **Build** a Daily Itinerary for {days} days using the Attractions data. Distribute the attractions logically (e.g., 3-4 per day).
4.  **Format** the output EXACTLY as the JSON below.

**CRITICAL RULES:**
- **NO HALLUCINATIONS**: Use strictly the Flight/Hotel/Attraction names, prices, and links provided in the raw data.
- **PRICE**: If price is missing in text, write "Check Link".
- **JSON ONLY**: Output ONLY valid JSON. No markdown formatting, no conversational text.

**STRICT OUTPUT FORMAT:**
{{
  "city_summary": "1 paragraph summary of {city}",
  "weather_current": "Summarize current weather from data",
  "weather_forecast": "Summarize forecast from data",
  "travel_dates": "Suggested dates in {month}",
  "flights": [
    {{"airline": "Name", "flight_number": "XX123", "departure": "Time", "arrival": "Time", "price": "Price", "link": "Link"}}
  ],
  "hotels": [
    {{"name": "Hotel Name", "price": "Price", "rating": "Rating", "address": "Address", "link": "Link"}}
  ],
  "itinerary": {{
      "Day 1": "Morning: [Attraction 1]. Afternoon: [Attraction 2]. Evening: [Activity].",
      "Day 2": "...",
      ... (for all {days} days)
  }}
}}
"""
        
        try:
             # Generative step
            messages = [
                SystemMessage(content=system_prompt)
            ]
            
            response = self.llm.invoke(messages)
            output = response.content
            
            # --- STAGE 3: PARSING & REPAIR ---
            parsed_output = self._parse_json_safely(output)
            return self._validate_and_repair_output(parsed_output)

        except Exception as e:
            logger.error(f"Error during synthesis: {e}")
            return {"error": str(e)}

    def _parse_json_safely(self, output: str) -> Dict[str, Any]:
        """Attempt to parse JSON with multiple fallback strategies."""
        import json
        
        # 1. Clean Markdown
        cleaned = self._clean_json_string(output)
        
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            pass
            
        # 2. Extract largest dictionary-like substring
        try:
            start = output.find('{')
            end = output.rfind('}') + 1
            if start != -1 and end != -1:
                return json.loads(output[start:end])
        except:
            pass
            
        logger.warning("Failed to parse JSON. Returning error dict.")
        return {"error": "Invalid JSON generated", "raw_output": output}

    def _validate_and_repair_output(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure all required keys exist in the output to prevent UI crashes."""
        required_keys = {
            "city_summary": "Info unavailable",
            "weather_current": "N/A",
            "weather_forecast": "N/A",
            "travel_dates": "N/A",
            "flights": [],
            "hotels": [],
            "itinerary": {}
        }
        
        # If input is not a dict (e.g. error string), force it to be one
        if not isinstance(data, dict):
            logger.error(f"Output validation failed: Expected dict, got {type(data)}")
            data = {}

        for key, default_val in required_keys.items():
            if key not in data:
                logger.warning(f"Key '{key}' missing from agent output. Adding default.")
                data[key] = default_val
                
        # Special check if itinerary is empty or malformed
        if not data.get("itinerary"):
            data["itinerary"] = {
                "Day 1": "Itinerary generation was incomplete. Please try again.",
            }
            
        return data

    def _clean_json_string(self, json_str: str) -> str:
        """Clean common JSON errors like trailing commas and unbalanced braces."""
        import re
        
        # Remove markdown code blocks
        if "```json" in json_str:
            json_str = json_str.split("```json")[1].split("```")[0]
        elif "```" in json_str:
            json_str = json_str.split("```")[1]
            
        json_str = json_str.strip()
        
        # Remove trailing commas
        json_str = re.sub(r",\s*([\]}])", r"\1", json_str)
        
        # Basic brace balancing (simple version)
        open_braces = json_str.count('{')
        close_braces = json_str.count('}')
        if open_braces > close_braces:
            json_str += '}' * (open_braces - close_braces)
            
        return json_str

if __name__ == "__main__":
    try:
        agent = TripPlannerAgent()
        print("Agent initialized successfully.")
    except Exception as e:
        print(f"Agent initialization failed: {e}")
