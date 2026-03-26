# state.py

from typing import TypedDict, Optional, Annotated
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


# This represents what we extracted from the user's query
class RestaurantIntent(TypedDict):
    cuisine: str            # "italian"
    vibe: list[str]         # ["live jazz", "romantic"]
    date: str               # "2025-01-10" (next Friday)
    time: str               # "20:00"
    budget_per_person: int  # 50 (half of $100 for 2 people)
    party_size: int         # 2
    location: str           # "New York City"


# This represents one restaurant candidate
class Restaurant(TypedDict):
    id: str
    name: str
    address: str
    rating: float
    price_range: str        # "$", "$$", "$$$"
    phone: str
    yelp_url: str
    has_jazz: bool
    available_slots: list[str]  # ["19:30", "20:00", "20:30"]


# This is the main state that flows through the whole graph
# Every key here can be read/written by any agent node
class ReservationState(TypedDict):
    query: str                              # raw user input
    intent: Optional[RestaurantIntent]      # parsed query
    candidates: list[Restaurant]            # Yelp results
    available: list[Restaurant]             # filtered by slot availability
    user_approved: Optional[bool]           # did user say yes?
    selected_restaurant: Optional[Restaurant]
    confirmation: Optional[str]             # booking confirmation text
    error: Optional[str]                    # any error message
    messages: Annotated[list[BaseMessage], add_messages]  # chat history



