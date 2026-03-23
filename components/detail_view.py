import streamlit as st
import plotly.graph_objects as go
from services.stock_data import get_company_overview, get_daily_time_series, get_financials
import concurrent.futures
import pandas as pd

def format_large_number(val):
    if val == "N/A" or pd.isna(val):
        return "N/A"
    try:
        val = float(val)
        if val >= 1e9:
            return f"${val/1e9:.2f}B"
        elif val >= 1e6:
            return f"${val/1e6:.2f}M"
        else:
            return f"${val:,.2f}"
    except (ValueError, TypeError):
        return "N/A"

def render_detail_view(ticker):
    # Fetch data in parallel
    with st.spinner(f"Loading overview, historical data, and financials for {ticker}..."):
        with concurrent.futures.ThreadPoolExecutor() as executor:
            future_info = executor.submit(get_company_overview, ticker)
            future_hist = executor.submit(get_daily_time_series, ticker)
            future_fin = executor.submit(get_financials, ticker)
            
            info = future_info.result()
            hist = future_hist.result()
            fin = future_fin.result()
            
    if info and "error" in info:
        st.error(f"Error fetching company overview: {info['error']}")
        return
        
    if isinstance(hist, dict) and "error" in hist:
        st.error(f"Error fetching historical data: {hist['error']}")
        return
        
    if not info:
        st.error(f"Could not fetch overview for ticker: {ticker}. It might be invalid or unsupported.")
        return
        
    # Header
    st.header(f"{info.get('shortName', info.get('longName', ticker))} ({ticker})")
            
    # KPI Metrics remapped to yfinance dict keys - 2 Row Grid
    r1_c1, r1_c2, r1_c3 = st.columns(3)
    
    with r1_c1:
        st.metric("Sector", info.get("sector", "N/A"))
        
    with r1_c2:
        mc = info.get("marketCap", 0)
        try:
            mc_val = float(mc)
            if mc_val >= 1e12:
                mc_str = f"${mc_val/1e12:.2f}T"
            elif mc_val >= 1e9:
                mc_str = f"${mc_val/1e9:.2f}B"
            else:
                mc_str = f"${mc_val:,.2f}"
            if mc_val == 0: mc_str = "N/A"
        except ValueError:
            mc_str = "N/A"
        st.metric("Market Cap", mc_str)
        
    with r1_c3:
        price = info.get("currentPrice", info.get("regularMarketPrice", info.get("previousClose", "N/A")))
        price_str = f"${price:.2f}" if isinstance(price, (int, float)) else str(price)
        st.metric("Latest Price", price_str)
        
    r2_c1, r2_c2, r2_c3 = st.columns(3)
    
    with r2_c1:
        pe = info.get("trailingPE", "N/A")
        pe_str = f"{pe:.2f}" if isinstance(pe, (int, float)) else str(pe)
        st.metric("P/E Ratio", pe_str)
        
    with r2_c2:
        st.metric("52-Week Low", f"${info.get('fiftyTwoWeekLow', 'N/A')}")
        
    with r2_c3:
        st.metric("52-Week High", f"${info.get('fiftyTwoWeekHigh', 'N/A')}")
        
    st.divider()
    
    # Financials Section
    st.subheader("Financials")
    if fin and "error" not in fin:
        col_ann, col_qtr = st.columns(2)
        
        with col_ann:
            ann = fin.get("annual", {})
            st.markdown("### **Annual Financials**")
            st.caption(f"Period Ending: **{ann.get('date', 'N/A')}**")
            c1, c2, c3 = st.columns(3)
            c1.metric("Revenue", format_large_number(ann.get("revenue")))
            c2.metric("Expenses", format_large_number(ann.get("expenses")))
            c3.metric("Net Income", format_large_number(ann.get("net_income")))
            
        with col_qtr:
            qtr = fin.get("quarterly", {})
            st.markdown("### **Quarterly Financials**")
            st.caption(f"Quarter Ending: **{qtr.get('date', 'N/A')}**")
            c4, c5, c6 = st.columns(3)
            c4.metric("Revenue", format_large_number(qtr.get("revenue")))
            c5.metric("Expenses", format_large_number(qtr.get("expenses")))
            c6.metric("Net Income", format_large_number(qtr.get("net_income")))
    else:
        err = fin.get("error", "Unknown error") if fin else "Data unavailable"
        st.warning(f"Financial statements unavailable for this equity (Error: {err})")
        
    st.divider()
    
    # Company Description
    st.subheader("About")
    industry = info.get('industry', 'N/A')
    exchange = info.get('exchange', 'N/A')
    st.caption(f"**Industry:** {industry} | **Exchange:** {exchange}")
    
    desc = info.get("longBusinessSummary", "No description available.")
    st.write(desc)
    
    st.divider()
    
    # Interactive Chart for the last 30 days
    if hist is not None and not hist.empty:
        st.subheader("Interactive Price History")
        fig = go.Figure()
        
        fig.add_trace(go.Candlestick(
            x=hist['Date'], 
            open=hist['Open'],
            high=hist['High'],
            low=hist['Low'],
            close=hist['Close'],
            name='Daily Price',
            increasing_line_color='#00FF00',
            decreasing_line_color='#FF4B4B'
        ))
        
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=10, b=0),
            height=500,
            xaxis=dict(
                showgrid=False,
                rangeslider_visible=True,
                rangeselector=dict(
                    buttons=list([
                        dict(count=7, label="1w", step="day", stepmode="backward"),
                        dict(count=1, label="1m", step="month", stepmode="backward"),
                        dict(count=3, label="3m", step="month", stepmode="backward"),
                        dict(count=6, label="6m", step="month", stepmode="backward"),
                        dict(count=1, label="YTD", step="year", stepmode="todate"),
                        dict(step="all", label="1y")
                    ]),
                    bgcolor="#1E2129",
                    activecolor="#2B2F3A"
                )
            ),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.1)')
        )
        st.plotly_chart(fig, use_container_width=True, theme="streamlit")
    else:
        st.warning("Historical daily chart data is unavailable for this equity.")
