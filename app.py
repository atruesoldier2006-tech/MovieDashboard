# =============================================================================
# 🎬 Movie Data Explorer (Streamlit Dashboard)
# Dataset: TMDB 5000 Movie Dataset
# =============================================================================
#
# Structure of this file:
#   1. Imports
#   2. Chart styling (dark theme)
#   3. Page header and section selector
#   4. Data loading
#   5. Data cleaning and new columns
#   6. Sidebar filters
#   7. Dashboard sections (Overview, Genre Analysis, Profitability,
#      Yearly Trends, Popularity vs Ratings, Movie Details)
# =============================================================================


# -----------------------------------------------------------------------------
# 1. IMPORTS
# -----------------------------------------------------------------------------
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
import json
import os

# Page configuration
st.set_page_config(
    page_title="Movie Data Explorer",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Cinema Theme
st.markdown("""
    <style>
    /* Main background */
    .stApp {
        background-color: #0B0F19;
        color: #F5F5F5;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Headings */
    h1, h2, h3 {
        color: #FFFFFF;
        font-family: sans-serif;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #151B2B;
    }

    /* Buttons */
    .stButton > button {
        background-color: #FF3B5C;
        color: white;
        border: none;
        border-radius: 8px;
    }

    .stButton > button:hover {
        background-color: #D92D4B;
        color: white;
    }

    /* Metric cards */
    [data-testid="stMetric"] {
        background-color: #151B2B;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #252D40;
    }
    </style>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# 2. CHART STYLING
# -----------------------------------------------------------------------------
# Dark cinema style applied to every Matplotlib chart
mpl.rcParams.update({
    "figure.facecolor": "#0E1117",
    "axes.facecolor": "#1B1F2A",
    "axes.edgecolor": "#AAAAAA",
    "axes.labelcolor": "#FAFAFA",
    "text.color": "#FAFAFA",
    "xtick.color": "#FAFAFA",
    "ytick.color": "#FAFAFA",
    "grid.color": "#555555",
    "savefig.facecolor": "#0E1117"
})


# -----------------------------------------------------------------------------
# 3. PAGE HEADER AND SECTION SELECTOR
# -----------------------------------------------------------------------------
st.title("🎬 Movie Data Explorer")

st.markdown("""
Explore movie ratings, genres, release years, and revenue.

**What you can do**
- Filter movies by genre, rating, and release year.
- Compare movie ratings and revenue.
- View cleaned movie data.
- Download filtered results as a CSV file.
""")

st.divider()

st.markdown("""
### Dashboard Sections
Use the sections below to explore the movie dataset:
""")

# Choose which dashboard section to display
section = st.radio(
    "Choose a section",
    [
        "Overview",
        "Genre Analysis",
        "Profitability",
        "Yearly Trends",
        "Popularity vs Ratings",
        "Movie Details"
    ],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()

st.caption(
    "Dataset: TMDB 5000 Movie Dataset. "
    "Revenue and budget values are in USD."
)


# -----------------------------------------------------------------------------
# 4. DATA LOADING
# -----------------------------------------------------------------------------
# Use the uploaded CSV first, then a local copy, otherwise stop the app
uploaded_file = st.file_uploader(
    "Upload the TMDB 5000 Movie Dataset CSV",
    type=["csv"]
)

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
elif os.path.exists("tmdb_5000_movies.csv"):
    df = pd.read_csv("tmdb_5000_movies.csv")
else:
    st.info("Please upload tmdb_5000_movies.csv to use the dashboard.")
    st.stop()


# -----------------------------------------------------------------------------
# 5. DATA CLEANING AND NEW COLUMNS
# -----------------------------------------------------------------------------

# --- Remove duplicates ---
# Remove duplicate movie IDs
df = df.drop_duplicates(subset=["id"]).copy()

# --- Rename columns ---
df = df.rename(columns={
    "title": "Movie",
    "release_date": "Release_Date",
    "vote_average": "Rating",
    "vote_count": "Vote_Count",
    "revenue": "Revenue",
    "budget": "Budget",
    "popularity": "Popularity"
})

# --- Dates ---
# Convert release dates and extract the year
df["Release_Date"] = pd.to_datetime(
    df["Release_Date"], errors="coerce"
)
df["Year"] = df["Release_Date"].dt.year


# --- Genres ---
# Convert genre JSON text into readable names (e.g. "Action, Drama")
def extract_genres(value):
    try:
        return ", ".join(
            item["name"] for item in json.loads(value)
        )
    except (TypeError, ValueError, KeyError):
        return "Unknown"


df["Genre"] = df["genres"].apply(extract_genres)

# --- Numeric columns ---
# Convert numeric columns safely (invalid values become NaN)
for col in [
    "Rating", "Vote_Count", "Revenue",
    "Budget", "Popularity"
]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# --- Titles ---
# Remove records without a usable title
df = df.dropna(subset=["Movie"]).copy()
df = df[df["Movie"].str.strip() != ""].copy()

# --- Money columns ---
# Convert dollars into millions of dollars
df["Revenue_Millions"] = df["Revenue"] / 1_000_000
df["Budget_Millions"] = df["Budget"] / 1_000_000

# Estimated profit in millions of USD
df["Profit_Millions"] = (
    df["Revenue_Millions"] - df["Budget_Millions"]
)

# Profit margin: percentage of revenue remaining after budget
df["Profit_Margin"] = (
    df["Profit_Millions"] / df["Revenue_Millions"] * 100
).where(df["Revenue_Millions"] > 0)

# Return on investment (ROI), based on the recorded budget
df["ROI"] = (
    df["Profit_Millions"] / df["Budget_Millions"] * 100
).where(df["Budget_Millions"] > 0)

# Rows with missing years are kept for analyses that don't need a year
st.caption(f"Dataset loaded: {len(df):,} movies")


# -----------------------------------------------------------------------------
# 6. SIDEBAR FILTERS
# -----------------------------------------------------------------------------

# --- Genre dropdown ---
# Build a list of individual genres (movies can have several)
all_genres = sorted({
    genre.strip()
    for genres in df["Genre"].dropna()
    for genre in genres.split(", ")
    if genre.strip() and genre.strip() != "Unknown"
})

selected_genre = st.sidebar.selectbox(
    "Choose a genre",
    ["All"] + all_genres
)

# --- Rating slider ---
min_rating = st.sidebar.slider(
    "Minimum rating",
    min_value=0.0,
    max_value=10.0,
    value=7.0,
    step=0.1
)

# --- Release year slider ---
# Use only valid years to configure the slider
valid_years = df["Year"].dropna().astype(int)

min_year, max_year = st.sidebar.slider(
    "Release year range",
    min_value=int(valid_years.min()),
    max_value=int(valid_years.max()),
    value=(int(valid_years.min()), int(valid_years.max()))
)

# --- Vote count slider ---
min_votes = st.sidebar.slider(
    "Minimum number of votes",
    min_value=0,
    max_value=1000,
    value=100,
    step=50
)

# --- Apply all filters ---
filtered_df = df.copy()

# Genre filter
if selected_genre != "All":
    filtered_df = filtered_df[
        filtered_df["Genre"].apply(
            lambda genres: selected_genre in genres.split(", ")
        )
    ]

# Rating, year, and vote filters
filtered_df = filtered_df[
    (filtered_df["Rating"] >= min_rating)
    & filtered_df["Year"].between(min_year, max_year)
    & (filtered_df["Vote_Count"] >= min_votes)
]

# Stop if nothing matches
if filtered_df.empty:
    st.warning("No movies match these filters. Try changing your selections.")
    st.stop()


# -----------------------------------------------------------------------------
# 7. DASHBOARD SECTIONS
# -----------------------------------------------------------------------------

# =============================================================================
# SECTION: OVERVIEW
# =============================================================================
if section == "Overview":

    # --- Genre summary table ---
    st.subheader("Genre Summary")

    genre_data = filtered_df[["Movie", "Genre", "Rating", "Revenue_Millions"]].copy()

    # One row per movie per genre
    genre_data["Genre"] = genre_data["Genre"].str.split(", ")
    genre_data = genre_data.explode("Genre")

    genre_data = genre_data[genre_data["Genre"] != "Unknown"]

    genre_summary = (
        genre_data.groupby("Genre")
        .agg(
            Movie_Count=("Movie", "nunique"),
            Average_Rating=("Rating", "mean"),
            Total_Revenue=("Revenue_Millions", "sum")
        )
        .reset_index()
    )

    genre_summary["Average_Rating"] = genre_summary["Average_Rating"].round(2)
    genre_summary["Total_Revenue"] = genre_summary["Total_Revenue"].round(2)

    st.dataframe(
        genre_summary.sort_values("Movie_Count", ascending=False),
        width="stretch",
        hide_index=True
    )

    # --- KPI cards ---
    st.subheader("📊 Dashboard Overview")
    st.divider()
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Movies Found",
        filtered_df["Movie"].nunique()
    )

    col2.metric(
        "Average Rating",
        f'{filtered_df["Rating"].mean():.2f}/10'
    )

    col3.metric(
        "Highest Revenue",
        f"${filtered_df['Revenue_Millions'].max():,.1f}M"
    )

    top_movie = filtered_df.loc[
        filtered_df["Rating"].idxmax(), "Movie"
    ]

    col4.metric("Top-Rated Movie", top_movie)
    st.write("")
    st.divider()

    # --- Chart: Top 10 movies by revenue ---
    st.subheader("Top 10 Movies by Revenue")

    top_revenue = (
        filtered_df.nlargest(10, "Revenue_Millions")
        .sort_values("Revenue_Millions")
    )

    fig1, ax1 = plt.subplots(figsize=(10, 5))

    bars = ax1.barh(
        top_revenue["Movie"],
        top_revenue["Revenue_Millions"],
        color="#FF3B5C"
    )

    ax1.set_xlabel("Revenue (Millions of USD)")
    ax1.set_ylabel("")
    ax1.bar_label(bars, fmt="%.0f", padding=3, fontsize=8)
    ax1.grid(axis="x", linestyle="--", alpha=0.3)
    ax1.set_axisbelow(True)

    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)

    # --- Chart: Top 10 highest-rated movies ---
    st.subheader("Top 10 Highest-Rated Movies")

    top_rated = (
        filtered_df.nlargest(10, "Rating")
        .sort_values("Rating")
    )

    fig2, ax2 = plt.subplots(figsize=(10, 5))

    bars = ax2.barh(
        top_rated["Movie"],
        top_rated["Rating"],
        color="#00D4FF"
    )

    ax2.set_xlabel("Rating out of 10")
    ax2.set_ylabel("")
    ax2.set_xlim(0, 10)
    ax2.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
    ax2.grid(axis="x", linestyle="--", alpha=0.3)
    ax2.set_axisbelow(True)

    fig2.tight_layout()
    st.pyplot(fig2)
    plt.close(fig2)


# =============================================================================
# SECTION: GENRE ANALYSIS
# =============================================================================
elif section == "Genre Analysis":
    st.subheader("Genre Performance Analysis")
    st.divider()

    # Split multi-genre movies into individual genres
    genre_chart_data = filtered_df[
        ["Movie", "Genre", "Rating", "Revenue_Millions"]
    ].copy()

    genre_chart_data["Genre"] = genre_chart_data["Genre"].str.split(", ")
    genre_chart_data = genre_chart_data.explode("Genre")

    genre_chart_data = genre_chart_data[
        genre_chart_data["Genre"].notna()
        & (genre_chart_data["Genre"] != "Unknown")
    ]

    # --- Chart: Top 10 genres by total revenue ---
    genre_revenue = (
        genre_chart_data.groupby("Genre")["Revenue_Millions"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    st.write("### Top 10 Genres by Total Revenue")

    fig6, ax6 = plt.subplots(figsize=(10, 5))
    genre_revenue.plot(kind="barh", ax=ax6, color="#FF3B5C")

    ax6.set_xlabel("Total Revenue (Millions of USD)")
    ax6.set_ylabel("")
    ax6.grid(axis="x", linestyle="--", alpha=0.3)
    ax6.set_axisbelow(True)

    fig6.tight_layout()
    st.pyplot(fig6)
    plt.close(fig6)

    # --- Chart: Top 10 genres by average rating ---
    genre_rating = (
        genre_chart_data.groupby("Genre")["Rating"]
        .mean()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    st.write("### Top 10 Genres by Average Rating")

    fig7, ax7 = plt.subplots(figsize=(10, 5))
    genre_rating.plot(kind="barh", ax=ax7, color="#00D4FF")

    ax7.set_xlabel("Average Rating out of 10")
    ax7.set_ylabel("")
    ax7.set_xlim(0, 10)
    ax7.grid(axis="x", linestyle="--", alpha=0.3)
    ax7.set_axisbelow(True)

    fig7.tight_layout()
    st.pyplot(fig7)
    plt.close(fig7)


# =============================================================================
# SECTION: PROFITABILITY
# =============================================================================
elif section == "Profitability":
    st.subheader("Top 10 Movies by Estimated Profit")

    # Exclude movies with missing or zero revenue/budget
    profit_df = filtered_df[
        (filtered_df["Revenue"] > 0)
        & (filtered_df["Budget"] > 0)
    ].copy()

    if not profit_df.empty:
        top_profit = (
            profit_df.nlargest(10, "Profit_Millions")
            .sort_values("Profit_Millions")
        )

        fig3, ax3 = plt.subplots(figsize=(10, 5))

        bars = ax3.barh(
            top_profit["Movie"],
            top_profit["Profit_Millions"],
            color="#FF3B5C"
        )

        ax3.set_xlabel("Estimated Profit (Millions of USD)")
        ax3.set_ylabel("")
        ax3.bar_label(bars, fmt="%.1f", padding=3, fontsize=8)
        ax3.grid(axis="x", linestyle="--", alpha=0.3)
        ax3.set_axisbelow(True)

        fig3.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

    else:
        st.info("No movies with valid budget and revenue match these filters.")


# =============================================================================
# SECTION: YEARLY TRENDS
# =============================================================================
elif section == "Yearly Trends":
    st.subheader("Movie Trends Over Time")
    st.divider()

    # Group movies by release year
    yearly_data = (
        filtered_df.dropna(subset=["Year"])
        .assign(Year=lambda data: data["Year"].astype(int))
        .groupby("Year")
        .agg(
            Movie_Count=("Movie", "nunique"),
            Average_Rating=("Rating", "mean")
        )
        .reset_index()
    )

    # --- Chart 1: Number of movies released each year ---
    st.write("### Movies Released by Year")

    fig4, ax4 = plt.subplots(figsize=(12, 5))

    ax4.plot(
        yearly_data["Year"],
        yearly_data["Movie_Count"],
        marker="o",
        color="#00D4FF"
    )

    ax4.set_xlabel("Release Year")
    ax4.set_ylabel("Number of Movies")
    ax4.grid(True, linestyle="--", alpha=0.3)

    fig4.tight_layout()
    st.pyplot(fig4)
    plt.close(fig4)

    # --- Chart 2: Average rating by year ---
    st.write("### Average Movie Rating by Year")

    fig5, ax5 = plt.subplots(figsize=(12, 5))

    ax5.plot(
        yearly_data["Year"],
        yearly_data["Average_Rating"],
        marker="o",
        color="#B388FF"
    )

    ax5.set_xlabel("Release Year")
    ax5.set_ylabel("Average Rating")
    ax5.set_ylim(0, 10)
    ax5.grid(True, linestyle="--", alpha=0.3)

    fig5.tight_layout()
    st.pyplot(fig5)
    plt.close(fig5)


# =============================================================================
# SECTION: POPULARITY VS RATINGS
# =============================================================================
elif section == "Popularity vs Ratings":
    st.subheader("Movie Popularity vs. Ratings")

    scatter_data = filtered_df.dropna(
        subset=["Popularity", "Rating", "Vote_Count"]
    ).copy()

    if not scatter_data.empty:

        # --- Chart: Popularity vs rating scatter plot ---
        fig8, ax8 = plt.subplots(figsize=(10, 5))

        ax8.scatter(
            scatter_data["Popularity"],
            scatter_data["Rating"],
            alpha=0.5,
            color="#B388FF"
        )

        ax8.set_xlabel("TMDB Popularity")
        ax8.set_ylabel("Rating out of 10")
        ax8.set_title("Popularity vs. Audience Rating")
        ax8.set_ylim(0, 10)
        ax8.grid(True, linestyle="--", alpha=0.3)

        fig8.tight_layout()
        st.pyplot(fig8)
        plt.close(fig8)

        # --- Correlation between popularity and rating ---
        correlation = scatter_data[
            ["Popularity", "Rating"]
        ].corr().iloc[0, 1]

        if pd.notna(correlation):
            st.metric(
                "Popularity-Rating Correlation",
                f"{correlation:.2f}"
            )

            # Plain-language explanation of the correlation
            if correlation > 0.3:
                st.write(
                    "The filtered data shows a positive relationship: "
                    "more popular movies tend to have higher ratings."
                )
            elif correlation < -0.3:
                st.write(
                    "The filtered data shows a negative relationship: "
                    "more popular movies tend to have lower ratings."
                )
            else:
                st.write(
                    "The filtered data shows a weak linear relationship "
                    "between popularity and rating."
                )
    else:
        st.info("No valid popularity and rating data for these filters.")


# =============================================================================
# SECTION: MOVIE DETAILS
# =============================================================================
elif section == "Movie Details":
    st.subheader("Movie Details")

    # --- Search box ---
    search_movie = st.text_input(
        "Search for a movie",
        placeholder="Enter a movie name..."
    )

    display_df = filtered_df[
        filtered_df["Movie"].str.contains(
            search_movie,
            case=False,
            na=False
        )
    ].copy()

    # --- Results table ---
    st.dataframe(
        display_df.sort_values("Rating", ascending=False),
        width="stretch",
        hide_index=True
    )

    st.caption(f"Showing {len(display_df)} movie(s).")

    # --- CSV download ---
    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download filtered movies as CSV",
        data=csv_data,
        file_name="filtered_movies.csv",
        mime="text/csv"
    )