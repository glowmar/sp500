import streamlit as st
from services.stock_data import fetch_sp500_list
from streamlit_searchbox import st_searchbox

def perform_search(searchterm: str):
    sp500 = fetch_sp500_list()
    if not sp500:
        return []
        
    term = searchterm.lower() if searchterm else ""
    matches = []
    
    # Return top 15 matches for speed
    for item in sp500:
        if not term or term in item['ticker'].lower() or term in item['company'].lower():
            # st_searchbox expects tuples of (label, return_value)
            matches.append((f"{item['ticker']} - {item['company']}", item['ticker']))
            if len(matches) >= 15:
                break
                
    return matches

def render_search():
    # st_searchbox explicitly supports Escape keys and backspacing to clear the state
    suffix = st.session_state.get('search_key_suffix', 0)
    selected_ticker = st_searchbox(
        perform_search,
        placeholder="Type a ticker symbol or company name (e.g., Apple)...",
        clear_on_submit=False,
        key=f"search_stocks_typeahead_{suffix}"
    )
    
    return selected_ticker
