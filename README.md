# IMDb Top 250 TV Series Dashboard

Complete Python web scraping application for IMDb Top 250 TV Shows.

## Setup

```bash
pip install -r requirements.txt
```

## Run

**Scrape data:**
```bash
python scraper.py
```

**Launch dashboard:**
```bash
streamlit run app.py
```

## Files

- `scraper.py` — Scraper with CSV/SQLite storage
- `analysis.py` — Data analysis module  
- `app.py` — Streamlit multi-page dashboard
- `series.csv` / `series.db` — Generated data files

## Features

- Scrapes 100+ IMDb Top 250 TV series
- Collects: rank, title, year, rating, votes, genres, description, seasons, certificate
- Interactive filters and visualizations
- AI-powered rating trend prediction by year and genre
