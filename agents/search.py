# agents/search.py

import os
import requests
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()


def search_restaurants(state: dict) -> dict:
    """
    AGENT NODE 2: Search for restaurants matching the intent.

    Input  (from state): state["intent"]
    Output (to state):   state["candidates"] — list of Restaurant dicts
    """

    intent = state["intent"]
    yelp_key = os.getenv("YELP_API_KEY")
    tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    # ── STAGE 1: Yelp search ──────────────────────────────────────────────

    # Map budget to Yelp's price filter
    # Yelp uses: 1=$, 2=$$, 3=$$$, 4=$$$$
    budget = intent["budget_per_person"]
    if budget < 20:
        price_filter = "1"
    elif budget < 40:
        price_filter = "1,2"
    elif budget < 70:
        price_filter = "1,2,3"
    else:
        price_filter = "1,2,3,4"

    headers = {"Authorization": f"Bearer {yelp_key}"}

    params = {
        "term": f"{intent['cuisine']} restaurant",
        "location": intent["location"],
        "categories": "restaurants",
        "price": price_filter,
        "limit": 10,          # get top 10, we'll filter down
        "sort_by": "rating",
        "open_now": False     # we want results even if currently closed
    }

    print(f"🔍 Searching Yelp for {intent['cuisine']} restaurants in {intent['location']}...")

    resp = requests.get(
        "https://api.yelp.com/v3/businesses/search",
        headers=headers,
        params=params
    )

    if resp.status_code != 200:
        return {"error": f"Yelp API error: {resp.status_code} — {resp.text}"}

    businesses = resp.json().get("businesses", [])

    if not businesses:
        return {"error": "No restaurants found. Try a different location or cuisine."}

    # print(f"   Found {len(businesses)} on Yelp, checking for jazz...")

    # ── STAGE 2: Jazz verification via Tavily web search ──────────────────

    # We need to know which restaurants actually have live jazz.
    # Yelp's attributes don't reliably cover this, so we web-search for each.

    # needs_jazz = any("jazz" in v.lower() or "live music" in v.lower()
    #                  for v in intent.get("vibe", []))

    candidates = []

    # for business in businesses[:7]:  # check top 7 to save Tavily quota
    #     name = business["name"]
    #     city = intent["location"]

    #     has_jazz = False

    #     if needs_jazz:
    #         # Web search: does this restaurant have live jazz on Fridays?
    #         search_result = tavily.search(
    #             query=f'"{name}" {city} live jazz music friday',
    #             max_results=3
    #         )
    #         results_text = " ".join(
    #             r.get("content", "") for r in search_result.get("results", [])
    #         ).lower()

    #         has_jazz = (
    #             "jazz" in results_text or
    #             "live music" in results_text or
    #             "live band" in results_text
    #         )

    #         # Skip restaurants that don't have jazz if that's what we need
    #         if not has_jazz:
    #             print(f"   ❌ {name} — no jazz found")
    #             continue

    #         print(f"   ✅ {name} — jazz confirmed!")
    #     else:
    #         print(f"   ✅ {name} — added")

    #     # Build the restaurant dict
        restaurant = {
            "id": business["id"],
            "name": name,
            "address": ", ".join(business["location"]["display_address"]),
            "rating": business.get("rating", 0),
            "price_range": business.get("price", "$$"),
            "phone": business.get("display_phone", "Call for reservations"),
            "yelp_url": business.get("url", ""),
            "available_slots": []
        }

        candidates.append(restaurant)

        # Stop once we have 5 good candidates
        if len(candidates) >= 5:
            break

    if not candidates:
        return {"error": "Found restaurants but none confirmed live jazz. Try broadening your search."}

    return {"candidates": candidates}