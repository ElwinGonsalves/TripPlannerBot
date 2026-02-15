import streamlit as st
import json
import pandas as pd
import logging
import re
from agent import TripPlannerAgent
from utils.config import Config

# Configure logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page Configuration
st.set_page_config(
    page_title="AI Trip Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for modern UI
st.markdown("""
    <style>
    /* Force Light Blue Background */
    .stApp {
        background-color: #E3F2FD;
    }
    
    /* Force all text in the main container to be Black */
    .main .block-container, .main .block-container div, .main .block-container p, .main .block-container span, .main .block-container label {
        color: #000000 !important;
    }

    /* Target the Spinner specifically */
    .stSpinner > div > div {
        color: #000000 !important;
    }
    
    /* Card Styling with Strict Colors */
    .card {
        background-color: #ffffff !important;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        margin-bottom: 20px;
        border: 1px solid #e0e0e0;
        transition: transform 0.2s;
    }
    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(0,0,0,0.15);
        border-color: #0061f2;
    }
    
    /* TEXT OVERRIDES INSIDE CARDS: FORCE BLACK */
    .card h1, .card h2, .card h3, .card h4, .card h5, .card h6, .card p, .card span, .card div, .card small {
        color: #000000 !important;
    }
    
    /* Specific overrides for Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #000000 !important;
        font-family: 'Helvetica Neue', sans-serif;
    }
    
    /* Button Styling */
    .stButton>button {
        background: linear-gradient(135deg, #0061f2, #00ba88);
        color: white !important;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1rem;
    }
    
    /* Custom Classes for Tags */
    .price-tag {
        background-color: #e6fcf5;
        color: #0ca678 !important;
        font-weight: 700;
        padding: 4px 8px;
        border-radius: 4px;
        font-size: 0.95em;
    }
    
    /* JSON Output Text Color */
    .css-16idsys p {
        color: #000000 !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/clouds/100/000000/airplane-take-off.png", width=100)
    st.title("AI Trip Planner")
    st.markdown("---")
    
    city = st.text_input("🌍 Destination City", "Paris")
    days = st.slider("📅 Number of Days", 1, 14, 3)
    month = st.selectbox("🗓️ Month of Travel", [
        "January", "February", "March", "April", "May", "June", 
        "July", "August", "September", "October", "November", "December"
    ], index=5)
    
    budget = st.selectbox("💰 Budget Range", [
        "Low ($0 - $1000)", 
        "Medium ($1000 - $2500)", 
        "High ($2500 - $5000)", 
        "Luxury ($5000+)"
    ], index=1)
    
    st.markdown("---")
    generate_btn = st.button("✨ Generate Itinerary")
    


def display_itinerary(data):
    """Render the structured itinerary data with premium UI."""
    if not isinstance(data, dict):
        st.error("Invalid Data Format")
        return

    # Hero Section
    st.markdown(f"# ✈️ Trip to {city}")
    st.markdown(f"#### 📅 {data.get('travel_dates', 'Dates TBD')}")
    
    # City Summary Card
    city_summary = data.get("city_summary", "No summary available.")
    st.markdown(f"""
    <div class="card" style="background-color: #ffffff; color: #000000; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
        <h3 style="color: #000000; font-family: 'Helvetica Neue', sans-serif;">🏛️ City Guide</h3>
        <p style="color: #000000;">{city_summary}</p>
    </div>
    """, unsafe_allow_html=True)

    # Weather & Logistics
    col1, col2 = st.columns([1, 2])
    
    with col1:
        weather_curr = data.get('weather_current', 'N/A')
        weather_forecast = data.get('weather_forecast', 'N/A')
        
        st.markdown(f"""
        <div class="card" style="background-color: #ffffff; color: #000000; padding: 20px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
            <h3 style="color: #000000; font-family: 'Helvetica Neue', sans-serif;">🌤️ Weather</h3>
            <p style="color: #000000;"><strong>Current:</strong> {weather_curr}</p>
            <p style="color: #000000;"><small><strong>Forecast:</strong> {weather_forecast}</small></p>
        </div>
        """, unsafe_allow_html=True)
        
    # Hotels Grid
    with col2:
        st.subheader("🏨 Recommended Hotels")
        hotels = data.get("hotels", [])
        if isinstance(hotels, list) and hotels:
            # Create rows of 2
            for i in range(0, len(hotels), 2):
                h_cols = st.columns(2)
                for j in range(2):
                    if i + j < len(hotels):
                        hotel = hotels[i+j]
                        with h_cols[j]:
                            name = hotel.get('name', 'Unknown Hotel')
                            price = hotel.get('price', 'Check Link')
                            rating = hotel.get('rating', 'N/A')
                            link = hotel.get('link', '#')
                            
                            st.markdown(f"""
                            <div class="card hotel-card">
                                <h4>{name}</h4>
                                <p>⭐ {rating}</p>
                                <p class="price-tag">{price}</p>
                                <a href="{link}" target="_blank" style="text-decoration:none;">
                                    <button style="background:#FF4B4B;color:white;border:none;padding:5px 10px;border-radius:5px;cursor:pointer;">
                                        Book Now ↗
                                    </button>
                                </a>
                            </div>
                            """, unsafe_allow_html=True)
        else:
            st.info("No hotel data found.")

    st.markdown("---")



    st.markdown("---")

    # Flights Section
    st.subheader("✈️ Flight Options")
    flights = data.get("flights", [])
    
    if isinstance(flights, list) and flights:
        for flight in flights:
            if isinstance(flight, dict):
                airline = flight.get('airline', 'Airline')
                flight_no = flight.get('flight_number', '')
                dept = flight.get('departure', 'TBD')
                arr = flight.get('arrival', 'TBD')
                price = flight.get('price', 'Check Link')
                link = flight.get('link', '#')

                st.markdown(f"""
                <div class="card" style="border-left: 5px solid #4B8BFF;">
                    <div style="display:flex;justify-content:space-between;align-items:center;">
                        <div>
                            <h4>{airline} <small style="color:gray;">{flight_no}</small></h4>
                            <p>🛫 {dept} ➝ 🛬 {arr}</p>
                        </div>
                        <div style="text-align:right;">
                            <p class="price-tag">{price}</p>
                            <a href="{link}" target="_blank" style="text-decoration:none;">
                                <button style="background:#4B8BFF;color:white;border:none;padding:5px 15px;border-radius:5px;cursor:pointer;">
                                    View Deal
                                </button>
                            </a>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                 st.info(flight)
    else:
        st.info("No specific flight data found.")

    st.markdown("---")

    # Day-wise Itinerary
    st.subheader("🗓️ Daily Itinerary")
    itinerary = data.get("itinerary", {})
    
    try:
        if isinstance(itinerary, dict) and itinerary:
            # Robust sorting using regex to find the first number in the key
            def sort_key(k):
                k_str = str(k).lower()
                match = re.search(r'\d+', k_str)
                if match:
                    return int(match.group())
                
                word_map = {
                    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                    "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10
                }
                for word, val in word_map.items():
                    if word in k_str:
                        return val
                
                return 999
                
            sorted_days = sorted(itinerary.keys(), key=sort_key)
            
            # Vertical Timeline with Inline CSS
            for day in sorted_days:
                content = itinerary[day]
                if isinstance(content, dict):
                    # Convert dict to string for display
                    content_str = "<br>".join([f"<b>{k}:</b> {v}" for k, v in content.items()])
                else:
                    content_str = str(content)
                
                st.markdown(f"""
                <div style="border-left: 3px solid #0061f2; padding-left: 20px; margin-bottom: 20px;">
                    <h3 style="color: #0061f2; margin-top: 0; font-family: 'Helvetica Neue', sans-serif;">{day}</h3>
                    <div style="background-color: #ffffff; color: #000000; padding: 15px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.05);">
                        <p style="color: #000000; margin: 0;">{content_str}</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        else:
            st.write("Itinerary details available in raw format:")
            st.write(itinerary)
            
    except Exception as e:
        st.error(f"Could not display structured itinerary: {e}")
        with st.expander("View Raw Itinerary"):
            st.write(itinerary)

# Main Execution
if generate_btn:
    if not Config.GROQ_API_KEY:
        st.error("Missing API Keys! Please configure .env file.")
    else:
        try:
            with st.spinner("🤖 AI is planning your trip... fetching live data..."):
                agent = TripPlannerAgent()
                result = agent.plan_trip(city, days, month, budget)
                
                if "error" in result:
                    st.error("An error occurred during planning.")
                    st.json(result)
                else:
                    display_itinerary(result)
                    
                    with st.expander("🛠️ Debug Information (Raw JSON)"):
                         st.markdown(f"""
                         <div style='background-color: white; padding: 10px; border-radius: 5px; color: black;'>
                            <pre style='color: black; white-space: pre-wrap;'>{json.dumps(result, indent=2)}</pre>
                         </div>
                         """, unsafe_allow_html=True)
                        
        except Exception as e:
            st.error(f"Application Error: {e}")
            logger.error(f"UI Error: {e}")
