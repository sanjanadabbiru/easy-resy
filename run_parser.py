# run_parser.py
from agents.parser import parse_query
from state import *

def main():
    try:
        result = parse_query({'query': 'I need an Indian celebratory rooftop spot in Dallas for 5 people this Sunday at 7pm. Must be halal and no alcohol. Total budget $300.', 'messages': []})  
        print(result)
    except Exception as e:
        print(f"\n💥 CRASHED: {e}")

if __name__ == "__main__":
    main()