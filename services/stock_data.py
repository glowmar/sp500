import streamlit as st
import pandas as pd
import yfinance as yf
import json
import os
import time

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
SP500_FILE = os.path.join(DATA_DIR, "sp500.json")

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

@st.cache_data(ttl=86400) # cache for 24 hours
def fetch_sp500_list():
    """Scrapes S&P 500 list from Wikipedia and caches it to a local JSON file."""
    ensure_data_dir()
    
    # Check if we have a fresh file
    if os.path.exists(SP500_FILE):
        file_age = time.time() - os.path.getmtime(SP500_FILE)
        if file_age < 86400: # 1 Day
            try:
                with open(SP500_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                pass # Fall through to scrape if invalid
                
    try:
        import urllib.request
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'})
        with urllib.request.urlopen(req) as response:
            html = response.read()
        tables = pd.read_html(html)
        df = tables[0]
        # Get Symbol and Security columns
        results = []
        for _, row in df.iterrows():
            ticker = row['Symbol'].replace('.', '-')
            results.append({
                "ticker": ticker,
                "company": row['Security']
            })
            
        with open(SP500_FILE, 'w') as f:
            json.dump(results, f)
            
        return results
    except Exception as e:
        st.error(f"Failed to fetch S&P 500 list from Wikipedia: {e}")
        # Try to return cached version even if stale
        if os.path.exists(SP500_FILE):
            try:
                with open(SP500_FILE, 'r') as f:
                    return json.load(f)
            except Exception:
                return []
        return []


@st.cache_data(ttl=3600)
def get_company_overview(ticker: str):
    """Uses yfinance to comprehensively get company metrics."""
    if not ticker:
        return None
    try:
        t = yf.Ticker(ticker)
        info = t.info
        if not info or ("symbol" not in info.keys() and "shortName" not in info.keys()):
             return None
        return info
    except Exception as e:
        return {"error": str(e)}

@st.cache_data(ttl=3600)
def get_daily_time_series(ticker: str):
    """Uses yfinance.Ticker to serve as the local /api/stock/<ticker> endpoint mapping for UI parity."""
    if not ticker:
        return None
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period="1mo")
        if hist.empty:
            return None
            
        # Format the DataFrame
        df = hist.reset_index()
        # Ensure Date column standardizes
        if "Date" in df.columns:
            df["Date"] = pd.to_datetime(df["Date"])
        elif "Datetime" in df.columns:
            df["Date"] = pd.to_datetime(df["Datetime"])
            
        return df
    except Exception as e:
        return {"error": str(e)}

@st.cache_data(ttl=86400)
def get_financials(ticker: str):
    try:
        import yfinance as yf
        import pandas as pd
        stock = yf.Ticker(ticker)
        ann = stock.financials
        qtr = stock.quarterly_financials
        
        def extract_metrics(df):
            if df is None or df.empty:
                return {"revenue": "N/A", "expenses": "N/A", "net_income": "N/A", "date": "N/A"}
            
            recent_col = df.columns[0]
            date_str = recent_col.strftime('%Y-%m-%d') if hasattr(recent_col, 'strftime') else str(recent_col)
            
            def safe_get(key):
                if key in df.index:
                    val = df.loc[key].iloc[0]
                    return val if not pd.isna(val) else "N/A"
                return "N/A"
                
            rev = safe_get('Total Revenue')
            ni = safe_get('Net Income')
            
            cor = safe_get('Cost Of Revenue')
            oe = safe_get('Operating Expense')
            
            exp = "N/A"
            if cor != "N/A" or oe != "N/A":
                c_val = cor if cor != "N/A" else 0
                o_val = oe if oe != "N/A" else 0
                exp = c_val + o_val
            
            return {"revenue": rev, "expenses": exp, "net_income": ni, "date": date_str}
            
        return {"annual": extract_metrics(ann), "quarterly": extract_metrics(qtr)}
    except Exception as e:
        return {"error": str(e)}
