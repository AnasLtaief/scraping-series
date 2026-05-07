import pandas as pd
import numpy as np

def load_data(csv_file="series.csv"):
    try:
        df = pd.read_csv(csv_file)
        return df
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return None

def compute_stats(df):
    if df is None or df.empty:
        return {}
    stats = {
        "total_series": len(df),
        "avg_rating": round(float(df["rating"].mean()), 2),
        "median_rating": round(float(df["rating"].median()), 2),
        "min_rating": round(float(df["rating"].min()), 2),
        "max_rating": round(float(df["rating"].max()), 2),
        "avg_votes": int(df["votes"].mean()),
        "median_votes": int(df["votes"].median()),
        "min_votes": int(df["votes"].min()),
        "max_votes": int(df["votes"].max()),
        "most_common_genre": df["genres"].str.split(", ").explode().mode().iloc[0] if not df["genres"].empty else "N/A",
        "last_scraped": df["scraped_at"].max() if "scraped_at" in df.columns else "N/A"
    }
    return stats

def top_rated(df, n=5):
    if df is None or df.empty:
        return []
    return df.nlargest(n, "rating")[["rank", "title", "year", "rating", "votes", "genres"]].to_dict("records")

def bottom_rated(df, n=5):
    if df is None or df.empty:
        return []
    return df.nsmallest(n, "rating")[["rank", "title", "year", "rating", "votes", "genres"]].to_dict("records")

def top_voted(df, n=5):
    if df is None or df.empty:
        return []
    return df.nlargest(n, "votes")[["rank", "title", "year", "rating", "votes", "genres"]].to_dict("records")

def genre_frequency(df):
    if df is None or df.empty or "genres" not in df.columns:
        return {}
    genres = df["genres"].dropna().str.split(", ").explode()
    return genres.value_counts().to_dict()

if __name__ == "__main__":
    df = load_data()
    if df is not None:
        stats = compute_stats(df)
        print("Stats:", stats)
        print("Top 5 rated:", top_rated(df))
        print("Bottom 5 rated:", bottom_rated(df))
        print("Top 5 voted:", top_voted(df))
        print("Genre frequency:", genre_frequency(df))
