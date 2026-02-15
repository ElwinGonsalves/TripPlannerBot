# AI Trip Planner Agent ✈️

A production-ready AI Trip Planner built with Streamlit, LangChain, and Groq.
**Now using 100% Free Tools!**

## Features
- **Real-time Data**: 
    - Weather: Open-Meteo (Free)
    - Places: OpenStreetMap via Nominatim (Free)
    - Flights & Hotels: DuckDuckGo Search (Free)
- **AI Reasoning**: Uses Groq LLM (High-speed Llama 3) to synthesize data.
- **Structured Output**: strict JSON format ensuring reliable UI rendering.

## Setup

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Environment Variables**:
    - Copy `.env.example` to `.env`.
    - Fill in your API key:
        - **Groq API Key**: [Get here](https://console.groq.com/keys) (Free tier available)
    - *Note: No validation required for other tools.*

## Run the Application

```bash
streamlit run app.py
```

## Structure
- `app.py`: Streamlit Frontend
- `agent.py`: LangChain Agent Logic
- `tools/`: Custom Tool Wrappers (OSM, DDG, Open-Meteo)
- `utils/`: Configuration & Logging
