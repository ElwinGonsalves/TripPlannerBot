import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from tools.hotels import hotel_search_tool
from tools.attractions import attractions_tool
from tools.flights import flight_search_tool

def test_tools():
    print("Testing Hotel Search Tool...")
    try:
        hotels = hotel_search_tool.invoke({"city": "Paris", "budget": "$500-$1000"})
        print(f"Hotels Result: {hotels[:500]}...") # Print first 500 chars
    except Exception as e:
        print(f"Hotels Tool Failed: {e}")

    print("\nTesting Attractions Tool...")
    try:
        attractions = attractions_tool.invoke({"city": "Paris"})
        print(f"Attractions Result: {attractions[:500]}...")
    except Exception as e:
        print(f"Attractions Tool Failed: {e}")

    print("\nTesting Flight Tool...")
    try:
        flights = flight_search_tool.invoke({"origin": "DEL", "destination": "Paris", "travel_date": "June 1st"})
        print(f"Flights Result: {flights[:500]}...")
    except Exception as e:
        print(f"Flight Tool Failed: {e}")

if __name__ == "__main__":
    test_tools()
