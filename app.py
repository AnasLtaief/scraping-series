import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression
import subprocess
import os
import re

st.set_page_config(page_title="IMDb Top 250 TV Dashboard", layout="wide")

def load_data():
    if os.path.exists("series.csv"):
        return pd.read_csv("series.csv")
    return None

def run_scraper():
    with st.spinner("Scraping IMDb Top 250 TV Series..."):
        result = subprocess.run(["python", "scraper.py"], capture_output=True, text=True, timeout=600)
        if result.returncode == 0:
            st.success("Scraping completed!")
        else:
            st.error(f"Scraping failed: {result.stderr}")

def get_stats(df):
    if df is None or df.empty:
        return {}
    return {
        "total": len(df),
        "avg_rating": round(df["rating"].mean(), 2),
        "most_common_genre": df["genres"].str.split(", ").explode().mode().iloc[0] if not df["genres"].empty else "N/A",
        "last_scraped": df["scraped_at"].max() if "scraped_at" in df.columns else "N/A"
    }

# Sidebar navigation
page = st.sidebar.selectbox("Navigation", ["🏠 Accueil", "📊 Résultats", "🤖 Prédiction IA"])

if page == "🏠 Accueil":
    st.title("📺 IMDb Top 250 TV Series Dashboard")
    st.markdown("### Data scraping and analysis dashboard for IMDb's Top 250 TV Shows")

    df = load_data()
    stats = get_stats(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Series", stats.get("total", 0))
    col2.metric("Avg IMDb Rating", f"{stats.get('avg_rating', 0)} ⭐")
    col3.metric("Most Common Genre", stats.get("most_common_genre", "N/A"))
    col4.metric("Last Scraped", stats.get("last_scraped", "N/A")[:10] if stats.get("last_scraped") != "N/A" else "N/A")

    if st.button("🔄 Lancer le scraping"):
        run_scraper()
        st.rerun()

    st.subheader("Top 5 Highest Rated Series")
    if df is not None and not df.empty:
        top5 = df.nlargest(5, "rating")[["rank", "title", "year", "rating", "votes", "genres"]]
        st.dataframe(top5, use_container_width=True, hide_index=True)
    else:
        st.warning("No data available. Please run the scraper first.")

elif page == "📊 Résultats":
    st.title("📊 Résultats & Visualizations")
    df = load_data()

    if df is None or df.empty:
        st.warning("No data found. Please run the scraper first.")
        if st.button("🔄 Lancer le scraping"):
            run_scraper()
            st.rerun()
    else:
        all_genres = sorted(set([g.strip() for genres in df["genres"].dropna() for g in genres.split(",")]))
        genre_filter = st.multiselect("Genre", all_genres, default=all_genres)

        min_rating, max_rating = float(df["rating"].min()), float(df["rating"].max())
        rating_filter = st.slider("Rating Range", min_rating, max_rating, (min_rating, max_rating))

        min_year, max_year = int(df["year"].min()), int(df["year"].max())
        year_filter = st.slider("Year Range", min_year, max_year, (min_year, max_year))

        min_seasons = int(df["seasons"].min()) if "seasons" in df.columns else 1
        max_seasons = int(df["seasons"].max()) if "seasons" in df.columns else 1
        seasons_filter = st.slider("Number of Seasons", min_seasons, max_seasons, (min_seasons, max_seasons))

        def genre_match(genres_str):
            if not genre_filter or not isinstance(genres_str, str):
                return True
            return any(g.strip() in genre_filter for g in genres_str.split(","))

        filtered = df[
            df["rating"].between(rating_filter[0], rating_filter[1]) &
            df["year"].between(year_filter[0], year_filter[1]) &
            df.apply(lambda r: genre_match(r["genres"]), axis=1)
        ]
        if "seasons" in filtered.columns:
            filtered = filtered[filtered["seasons"].between(seasons_filter[0], seasons_filter[1])]

        st.dataframe(filtered, use_container_width=True, hide_index=True)

        col1, col2 = st.columns(2)
        with col1:
            fig1 = px.histogram(filtered, x="rating", nbins=20, title="IMDb Rating Distribution")
            st.plotly_chart(fig1, use_container_width=True)

        with col2:
            top10 = filtered.nlargest(10, "rating")
            fig2 = px.bar(top10, x="rating", y="title", orientation="h", title="Top 10 Highest Rated Series")
            st.plotly_chart(fig2, use_container_width=True)

        col3, col4 = st.columns(2)
        with col3:
            genre_counts = filtered["genres"].str.split(", ").explode().value_counts().nlargest(8)
            fig3 = px.pie(values=genre_counts.values, names=genre_counts.index, title="Top 8 Genres Distribution")
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            fig4 = px.scatter(filtered, x="votes", y="rating", size="seasons", hover_data=["title"], title="Rating vs Votes (bubble=seasons)")
            st.plotly_chart(fig4, use_container_width=True)

        decades = (filtered["year"] // 10 * 10).astype(int)
        decade_counts = decades.value_counts().sort_index()
        fig5 = px.bar(x=decade_counts.index, y=decade_counts.values, title="Series Released per Decade", labels={"x": "Decade", "y": "Count"})
        st.plotly_chart(fig5, use_container_width=True)

elif page == "🤖 Prédiction IA":
    st.title("🤖 Prédiction IA — Rating Trends")
    df = load_data()

    if df is None or df.empty:
        st.warning("No data found. Please run the scraper first.")
    else:
        yearly_avg = df.groupby("year")["rating"].mean().reset_index()
        yearly_avg = yearly_avg.sort_values("year")

        X = yearly_avg[["year"]]
        y = yearly_avg["rating"]
        model = LinearRegression()
        model.fit(X, y)
        r2 = model.score(X, y)

        future_years = pd.DataFrame({"year": range(int(yearly_avg["year"].max()) + 1, int(yearly_avg["year"].max()) + 6)})
        future_preds = model.predict(future_years[["year"]])

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=yearly_avg["year"], y=yearly_avg["rating"], mode="lines+markers", name="Historical Avg Rating"))
        fig.add_trace(go.Scatter(x=future_years["year"], y=future_preds, mode="lines+markers", name="Predicted", line=dict(dash="dash")))
        fig.update_layout(title="Average Rating Prediction by Year", xaxis_title="Year", yaxis_title="Avg Rating")
        st.plotly_chart(fig, use_container_width=True)

        col1, col2 = st.columns(2)
        col1.metric("Model R² Score", round(r2, 4))
        pred_df = pd.DataFrame({"Year": future_years["year"], "Predicted Avg Rating": future_preds})
        col2.dataframe(pred_df, use_container_width=True, hide_index=True)

        st.subheader("Genre Trend Prediction")
        all_genres = sorted(set([g.strip() for genres in df["genres"].dropna() for g in genres.split(",")]))
        selected_genre = st.selectbox("Select Genre", all_genres)

        genre_df = df[df["genres"].str.contains(selected_genre, na=False)]
        if len(genre_df) > 1:
            genre_yearly = genre_df.groupby("year")["rating"].mean().reset_index()
            Xg = genre_yearly[["year"]]
            yg = genre_yearly["rating"]
            gen_model = LinearRegression()
            gen_model.fit(Xg, yg)
            trend = "⬆ Trending Up" if gen_model.coef_[0] > 0 else "⬇ Trending Down"
            st.metric(f"{selected_genre} Genre Trend", trend, f"{gen_model.coef_[0]:.4f} slope")
        else:
            st.info("Not enough data for this genre trend prediction.")

if __name__ == "__main__":
    pass
