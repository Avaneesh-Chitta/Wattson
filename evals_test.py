import os
from dotenv import load_dotenv
from tavily import TavilyClient
from langfuse import get_client, observe
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry

openmeteo_url = os.getenv("OPEN_METEO")
load_dotenv()

from langfuse import get_client
from openinference.instrumentation.google_genai import (
    GoogleGenAIInstrumentor
)

# Initialise Langfuse
langfuse = get_client()

# Instrument Gemini
GoogleGenAIInstrumentor().instrument()

from google import genai

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

# Make an API call
response = client.models.generate_content(
    model="gemini-3.5-flash",
    contents="Explain grid-forming inverters."
)

print(response.text)

# Ensure pending traces are sent
langfuse.flush()

langfuse = get_client()
tavily = TavilyClient(
    api_key = os.getenv("TAVILY_API")
)

@observe(as_type="tool")
def tavily_search(query: str):

    results = tavily.search(
        query=query,
        search_depth="basic",
        max_results=5,
        include_answer=True
    )

    return results


# Test the search
response = tavily_search(
    "Latest developments in grid forming inverters"
)

print(response)

# Send traces to Langfuse
langfuse.flush()

"""
langfuse = get_client()
url = openmeteo_url
@observe(as_type="tool")
def get_weather(latitude: float, longitude: float):
    cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
    retry_session = retry(cache_session, retries = 5, backoff_factor=0.2)
    openmeteo = openmeteo_requests.Client(session=retry_session)
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": "temperature_2m",
    }
    responses = openmeteo.weather_api(openmeteo_url, params=params)
    return (responses)

response = get_weather(52.52, 13.41)
langfuse.flush()
"""