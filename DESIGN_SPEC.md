# DESIGN_SPEC.md - Flight Search Agent

## Overview
A Python-based ADK agent that helps users find and compare flights using the Amadeus API. The agent acts as a travel assistant, handling natural language queries to search for flights, filter by preferences (price, duration, stops), and provide detailed flight options with citations.

## Example Use Cases
- "Find me the cheapest flights from San Francisco to Tokyo next Tuesday."
- "What are the direct flights from London to Paris on June 15th returning on June 22nd?"
- "I need a flight to New York under $500 leaving tomorrow morning."

## Tools Required
- **Amadeus Flight Search Tool:** Custom tool to interface with the Amadeus Flight Offers Search API.
- **Amadeus Location Search Tool:** Custom tool to resolve city/airport names to IATA codes.
- **Load Web Page (Built-in):** To fetch additional travel information if needed.

## Constraints & Safety Rules
- Must use `gemini-3-flash-preview` in the `global` location.
- **No bookings without explicit user confirmation.**
- Always provide clear pricing and airline information.
- Use IATA codes internally but display full city/airport names to the user.

## Success Criteria
- Accurately converts natural language dates and locations to API parameters.
- Returns at least 3 relevant flight options for valid queries.
- Correctly handles API errors (e.g., no flights found, invalid IATA codes).

## Edge Cases to Handle
- Searches with no available flights.
- Ambiguous city names (e.g., "Springfield").
- Dates in the past or too far in the future.
- Handling API rate limits gracefully.
