# agents/parser.py

import json
import os
from datetime import datetime, timedelta
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()


def get_next_weekday(weekday_name: str) -> str:
    """
    Helper: converts "friday" → "2025-01-10" (the next upcoming Friday).
    weekday_name can be "monday", "tuesday", etc.
    """
    days = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    today = datetime.now()
    target = days.index(weekday_name.lower())
    days_ahead = target - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    target_date = today + timedelta(days=days_ahead)
    return target_date.strftime("%Y-%m-%d")


def parse_query(state: dict) -> dict:
    """
    AGENT NODE 1: Parse the natural language query into structured data.

    Input  (from state): state["query"] — the raw user string
    Output (to state):   state["intent"] — a RestaurantIntent dict
    """

    # Initialize the LLM
    # temperature=0 means deterministic output — we want consistent JSON, not creativity
    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        temperature=0,
        api_key=os.getenv("GROQ_API_KEY")
    )

    # The prompt tells the LLM exactly what we need
    prompt = ChatPromptTemplate.from_messages([
        ("system", """You are a restaurant query parser. Extract reservation details from the user's request.
CRITICAL RULE: You must capture NEGATIVE constraints (e.g., "no alcohol", "no nuts", "alcohol-free"). 
        If a user mentions a negative constraint, you MUST include it in the 'vibe' list prefixed with 'Constraints: '.
Return ONLY a valid JSON object with these exact fields:
{{
  "cuisine": "type of food, e.g. italian",
  "vibe": ["list", "of", "ambiance", "tags"],
  "day_of_week": "monday/tuesday/etc or specific date",
  "time": "HH:MM in 24-hour format",
  "budget_total": total budget as integer,
  "party_size": number of people as integer,
  "location": "city or neighborhood"
}}

Vibe Categories to extract:
        1. Ambiance (Romantic, Lively, Speakeasy)
        2. Features (Rooftop, Live Jazz, Open Kitchen)
        3. Occasion (Business, Celebratory, Family-friendly)
        4. Dietary/Ethical (Vegan-forward, Halal, Farm-to-table)
        5. Hard Constraints (No alcohol, No smoking)"""),
        ("human", "{query}")
    ])

    chain = prompt | llm
    response = chain.invoke({"query": state["query"]})

    # Parse the JSON the LLM returned
    try:
        data = json.loads(response.content.strip())
    except json.JSONDecodeError:
        # If LLM returned something weird, try to extract JSON from the response
        import re
        json_match = re.search(r'\{.*\}', response.content, re.DOTALL)
        if json_match:
            data = json.loads(json_match.group())
        else:
            return {"error": "Could not parse query. Please rephrase."}

    # Convert day name to actual date
    day = data.get("day_of_week", "friday").lower()
    if day in ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]:
        actual_date = get_next_weekday(day)
    else:
        actual_date = day  # assume they gave a real date

    budget_per_person = data["budget_total"] // data["party_size"]

    intent = {
        "cuisine": data["cuisine"],
        "vibe": data["vibe"],
        "date": actual_date,
        "time": data["time"],
        "budget_per_person": budget_per_person,
        "party_size": data["party_size"],
        "location": data["location"]
    }

    print(f"✅ Parsed intent: {intent}")
    return {"intent": intent}




