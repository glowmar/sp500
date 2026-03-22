import streamlit as st

def render_dashboard():
    st.subheader("Welcome to the Free Stock Search App")
    
    st.info("This application is powered by a 100% free data strategy using local Wikipedia scraping and yfinance market data.")
    
    st.markdown("""
    ### How to use:
    1. Enter a ticker symbol or company name in the search bar above (e.g., **IBM** or **Microsoft**).
    2. Press **Enter** to filter the S&P 500 index.
    3. Select your intended company from the dropdown.
    4. Click **View Details** to load the company overview and historical daily chart.
    """)
