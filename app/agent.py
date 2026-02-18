# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import datetime
import os

import google.auth
from amadeus import Client, ResponseError
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types

_, project_id = google.auth.default()
os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"

# Initialize Amadeus client
# These environment variables should be set: AMADEUS_API_KEY, AMADEUS_API_SECRET
try:
    amadeus = Client(
        client_id=os.getenv("AMADEUS_API_KEY"),
        client_secret=os.getenv("AMADEUS_API_SECRET")
    )
except ValueError:
    # Handle cases where credentials are not yet set (e.g., during collection/deployment)
    amadeus = None

def search_locations(keyword: str) -> str:
    """Searches for cities and airports to get their IATA codes.

    Args:
        keyword: The city or airport name to search for (e.g., "San Francisco").

    Returns:
        A formatted string containing a list of matching locations and their IATA codes.
    """
    if os.getenv("EVAL_MODE") == "true":
        if "san francisco" in keyword.lower():
            return "Found locations:\n- San Francisco (SFO) in United States\n"
        if "new york" in keyword.lower():
            return "Found locations:\n- New York (JFK) in United States\n- New York (LGA) in United States\n"
        return f"Found locations:\n- {keyword} (XXX) in Unknown\n"

    if not amadeus:
        return "Amadeus API is not configured. Please set AMADEUS_API_KEY and AMADEUS_API_SECRET."

    try:
        response = amadeus.reference_data.locations.get(
            keyword=keyword,
            subType="CITY,AIRPORT"
        )
        locations = response.data
        if not locations:
            return f"No locations found for keyword: {keyword}"
        
        result = "Found locations:\n"
        for loc in locations[:5]:
            result += f"- {loc['name']} ({loc['iataCode']}) in {loc['address']['countryName']}\n"
        return result
    except ResponseError as error:
        return f"Error searching locations: {error}"

def search_flights(
    origin_code: str,
    destination_code: str,
    departure_date: str,
    return_date: str = None,
    adults: int = 1,
    max_results: int = 5
) -> str:
    """Searches for flight offers between two locations.

    Args:
        origin_code: IATA code of the departure city/airport.
        destination_code: IATA code of the arrival city/airport.
        departure_date: Date of departure in YYYY-MM-DD format.
        return_date: Date of return in YYYY-MM-DD format (optional).
        adults: Number of adult travelers (default is 1).
        max_results: Maximum number of flight offers to return (default is 5).

    Returns:
        A formatted string containing flight offers with prices and airline info.
    """
    if os.getenv("EVAL_MODE") == "true":
        return (
            "Found 1 flight offers:\n\n"
            "Offer 1: Total Price: 500.00 USD\n"
            f"  Outbound (5H30M):\n"
            f"    - {origin_code} at {departure_date}T10:00:00 -> {destination_code} at {departure_date}T18:30:00 (Flight AA123)\n"
        )

    if not amadeus:
        return "Amadeus API is not configured. Please set AMADEUS_API_KEY and AMADEUS_API_SECRET."

    try:
        kwargs = {
            "originLocationCode": origin_code,
            "destinationLocationCode": destination_code,
            "departureDate": departure_date,
            "adults": adults,
            "max": max_results
        }
        if return_date:
            kwargs["returnDate"] = return_date

        response = amadeus.shopping.flight_offers_search.get(**kwargs)
        flights = response.data
        if not flights:
            return "No flight offers found for the given criteria."

        result = f"Found {len(flights)} flight offers:\n"
        for i, flight in enumerate(flights):
            price = flight['price']['total']
            currency = flight['price']['currency']
            itineraries = flight['itineraries']
            
            result += f"\nOffer {i+1}: Total Price: {price} {currency}\n"
            for j, itinerary in enumerate(itineraries):
                bound = "Outbound" if j == 0 else "Inbound"
                duration = itinerary['duration'].replace("PT", "")
                result += f"  {bound} ({duration}):\n"
                for segment in itinerary['segments']:
                    dep = segment['departure']
                    arr = segment['arrival']
                    result += f"    - {dep['iataCode']} at {dep['at']} -> {arr['iataCode']} at {arr['at']} (Flight {segment['carrierCode']}{segment['number']})\n"
        return result
    except ResponseError as error:
        return f"Error searching flights: {error}"


root_agent = Agent(
    name="flight_search_agent",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=(
        "You are a professional travel assistant specialized in flight searches. "
        "Your goal is to help users find the best flight options using the Amadeus API. "
        "\n\nGuidelines:\n"
        "1. If the user provides a city name, use `search_locations` to find the correct IATA code first.\n"
        "2. Once you have the IATA codes, use `search_flights` to find available offers.\n"
        "3. Present flight options clearly, including total price, airline/flight numbers, and duration.\n"
        "4. Always confirm details with the user before suggesting any booking (though you cannot perform bookings yet).\n"
        "5. Be polite and helpful. If no flights are found, suggest alternative dates or nearby airports."
    ),
    tools=[search_locations, search_flights],
)

app = App(
    root_agent=root_agent,
    name="app",
)
