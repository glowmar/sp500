# 📈 Stock Search Web App

**Version 1.0 — Stable Baseline**

A clean, dark-mode financial dashboard for exploring S&P 500 stocks — 100% free, no API keys required.

---

## Features

| Feature | Description |
|---|---|
| **S&P 500 Typeahead Search** | Filters the full index locally from a cached Wikipedia scrape |
| **yfinance Integration** | Fetches live price, KPIs, company overview, and financial statements |
| **2-Row KPI Header** | Row 1: Sector, Market Cap ($B/$T), Latest Price · Row 2: P/E Ratio, 52-Week High/Low |
| **Side-by-Side Financials** | Annual and Quarterly Revenue / Expenses / Net Income in parallel columns |
| **Interactive 30-Day Chart** | Plotly candlestick-style price history with dark-mode theming |
| **About Section** | Full company description with industry and exchange metadata |
| **Escape Key Reset** | Global `Esc` hotkey clears search and returns to the S&P 500 dashboard |

---

## Data Strategy

**100% free — no API keys needed.**

| Source | Data |
|---|---|
| [Wikipedia](https://en.wikipedia.org/wiki/List_of_S%26P_500_companies) | S&P 500 constituent list (scraped daily, cached to `data/sp500.json`) |
| [yfinance](https://pypi.org/project/yfinance/) | Live stock data, KPIs, historical prices, income statements |

---

## Project Structure

```
antigravity/
├── app.py                  # Main Streamlit entrypoint + global CSS
├── requirements.txt        # Python dependencies
├── data/
│   └── sp500.json          # Cached S&P 500 list (auto-refreshed daily)
├── services/
│   └── stock_data.py       # yfinance wrappers: overview, history, financials
└── components/
    ├── search.py           # Typeahead search component (streamlit-searchbox)
    ├── dashboard.py        # S&P 500 overview grid
    └── detail_view.py      # Full stock detail: KPIs, Financials, About, Chart
```

---

## Running Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Start the app
streamlit run app.py --server.port 8503
```

Visit: [http://localhost:8503](http://localhost:8503)

---

## Reverting to Version 1.0

This stable baseline is tagged in git as `v1.0`:

```bash
# See all tags
git tag

# Revert your working tree to exactly Version 1.0
git checkout v1.0

# To resume development from v1.0 as a new branch
git checkout -b my-new-feature v1.0
```

> **Note:** Running `git checkout v1.0` puts your repo in "detached HEAD" state.  
> Always create a new branch before making further changes.

---

## Version History

| Tag | Description |
|---|---|
| `v1.0` | Stable Baseline — Wikipedia + yfinance free data strategy, 2×3 KPI grid, side-by-side financials, Esc key reset |
