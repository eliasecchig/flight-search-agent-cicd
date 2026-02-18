import os
# Set dummy credentials before importing app.agent
os.environ["AMADEUS_API_KEY"] = "dummy_key"
os.environ["AMADEUS_API_SECRET"] = "dummy_secret"

import pytest
from unittest.mock import MagicMock, patch
from app.agent import search_locations, search_flights

@patch("app.agent.amadeus")
def test_search_locations_success(mock_amadeus):
    # Mock response
    mock_response = MagicMock()
    mock_response.data = [
        {"name": "San Francisco", "iataCode": "SFO", "address": {"countryName": "USA"}},
        {"name": "San Francisco Intl", "iataCode": "SFO", "address": {"countryName": "USA"}}
    ]
    mock_amadeus.reference_data.locations.get.return_value = mock_response

    result = search_locations("San Francisco")
    
    assert "Found locations:" in result
    assert "SFO" in result
    assert "San Francisco" in result

@patch("app.agent.amadeus")
def test_search_locations_no_results(mock_amadeus):
    mock_response = MagicMock()
    mock_response.data = []
    mock_amadeus.reference_data.locations.get.return_value = mock_response

    result = search_locations("NonexistentCity")
    
    assert "No locations found" in result

@patch("app.agent.amadeus")
def test_search_flights_success(mock_amadeus):
    mock_response = MagicMock()
    mock_response.data = [
        {
            "price": {"total": "500.00", "currency": "USD"},
            "itineraries": [
                {
                    "duration": "PT5H30M",
                    "segments": [
                        {
                            "departure": {"iataCode": "SFO", "at": "2026-06-15T10:00:00"},
                            "arrival": {"iataCode": "JFK", "at": "2026-06-15T18:30:00"},
                            "carrierCode": "AA",
                            "number": "123"
                        }
                    ]
                }
            ]
        }
    ]
    mock_amadeus.shopping.flight_offers_search.get.return_value = mock_response

    result = search_flights("SFO", "JFK", "2026-06-15")
    
    assert "Found 1 flight offers:" in result
    assert "500.00 USD" in result
    assert "AA123" in result

@patch("app.agent.amadeus")
def test_search_flights_no_results(mock_amadeus):
    mock_response = MagicMock()
    mock_response.data = []
    mock_amadeus.shopping.flight_offers_search.get.return_value = mock_response

    result = search_flights("SFO", "JFK", "2026-06-15")
    
    assert "No flight offers found" in result
