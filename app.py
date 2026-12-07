from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# ---------------------------------------------------------
# 1. Page Configuration & Dark Cinematic Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="Movie Analyzer",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

CINEMA_CSS = """
<style>
    .stApp {
        background-color: #0E1117;
        color: #F0F2F6;
    }
    section[data-testid="stSidebar"] {
        background-color: #161B22;
        border-right: 1px solid #262E3D;
    }
    /* Sidebar ke saare text, headings aur radio options ko visible banane ke liye */
    section[data-testid="stSidebar"] * {
        color: #F0F2F6 !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #F5C518 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: #1F2633;
        padding: 8px 12px;
        border-radius: 8px;
        margin-bottom: 6px;
        border: 1px solid #2E3748;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        border-color: #E50914;
        background-color: #262F40;
    }
    div[data-testid="stMetric"] {
        background-color: #161B22;
        border: 1px solid #2A3241;
        border-left: 4px solid #E50914;
        border-radius: 10px;
        padding: 14px 18px;
    }
    div[data-testid="stMetric"] label {
        color: #9BA3B4;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #F5C518;
        font-weight: 700;
    }
    .brand-box {
        background: linear-gradient(135deg, #1A1F2C 0%, #12161F 100%);
        border: 1px solid #2B3344;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 18px;
    }
    .brand-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #F5C518;
        margin: 0;
    }
    .brand-subtitle {
        font-size: 0.92rem;
        color: #A7B0C0;
        margin: 4px 0 0 0;
    }
    .detail-card {
        background-color: #161B22;
        border: 1px solid #2A3241;
        border-radius: 12px;
        padding: 20px;
    }
</style>
"""

st.markdown(CINEMA_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# 2. Data Loading & Cleaning Function
# ---------------------------------------------------------
@st.cache_data
def load_movie_data(csv_path: str) -> pd.DataFrame:
    """Load movies from CSV, clean whitespace, and handle invalid/missing values."""
    path = Path(csv_path)
    if not path.exists():
        return pd.DataFrame(
            columns=["movie_id", "title", "genre", "release_year", "rating", "director", "duration"]
        )

    df = pd.read_csv(path)

    expected_cols = ["movie_id", "title", "genre", "release_year", "rating", "director", "duration"]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = None

    # Clean text columns and drop rows missing essential text values
    df["title"] = df["title"].astype(str).str.strip()
    df["genre"] = df["genre"].astype(str).str.strip()
    df["director"] = df["director"].fillna("Unknown").astype(str).str.strip()
    df.loc[df["director"] == "", "director"] = "Unknown"

    df = df[
        (df["title"] != "")
        & (df["title"].str.lower() != "nan")
        & (df["genre"] != "")
        & (df["genre"].str.lower() != "nan")
    ].copy()

    # Convert numeric columns safely; invalid values become NaN
    df["release_year"] = pd.to_numeric(df["release_year"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["duration"] = pd.to_numeric(df["duration"], errors="coerce")
    df["movie_id"] = pd.to_numeric(df["movie_id"], errors="coerce")

    # Drop rows with invalid year, rating, or duration
    df = df.dropna(subset=["release_year", "rating", "duration"]).copy()

    # Filter realistic rating (0.0 to 10.0) and positive duration/year
    df = df[(df["rating"] >= 0.0) & (df["rating"] <= 10.0) & (df["duration"] > 0)].copy()

    df["release_year"] = df["release_year"].astype(int)
    df["duration"] = df["duration"].astype(int)
    df["rating"] = df["rating"].round(1)

    # Assign sequential IDs if movie_id is missing or invalid
    if df["movie_id"].isna().any():
        df["movie_id"] = range(1, len(df) + 1)
    else:
        df["movie_id"] = df["movie_id"].astype(int)

    return df.reset_index(drop=True)


# ---------------------------------------------------------
# 3. Analysis Helper Functions
# ---------------------------------------------------------
def compute_dashboard_kpis(df: pd.DataFrame) -> dict:
    """Compute live KPI metrics directly from the DataFrame."""
    total_movies = len(df)
    avg_rating = round(float(df["rating"].mean()), 2)

    highest_row = df.sort_values(by=["rating", "title"], ascending=[False, True]).iloc[0]
    highest_movie = f"{highest_row['title']} ({highest_row['rating']}/10)"

    genre_counts = df["genre"].value_counts()
    most_common_genre = f"{genre_counts.index[0]} ({int(genre_counts.iloc[0])})"

    return {
        "total_movies": total_movies,
        "avg_rating": avg_rating,
        "highest_movie": highest_movie,
        "most_common_genre": most_common_genre,
    }


def get_top_movies(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Return top N highest-rated movies."""
    top_df = df.sort_values(by=["rating", "release_year"], ascending=[False, False]).head(n)
    return top_df[["movie_id", "title", "genre", "release_year", "rating", "director", "duration"]].reset_index(
        drop=True
    )


def get_genre_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Return genre-wise movie count table."""
    counts = df["genre"].value_counts().reset_index()
    counts.columns = ["Genre", "Movie Count"]
    return counts


def get_year_distribution(df: pd.DataFrame) -> pd.DataFrame:
    """Return year-wise movie release count sorted chronologically."""
    year_df = df["release_year"].value_counts().sort_index().reset_index()
    year_df.columns = ["Release Year", "Movies Released"]
    return year_df


# ---------------------------------------------------------
# 4. Matplotlib Chart Builders (Dark Theme)
# ---------------------------------------------------------
def style_dark_axes(fig: plt.Figure, ax: plt.Axes, title: str, xlabel: str, ylabel: str) -> None:
    """Apply consistent dark cinematic styling to a Matplotlib figure and axes."""
    fig.patch.set_facecolor("#161B22")
    ax.set_facecolor("#0E1117")
    ax.set_title(title, color="#F5C518", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, color="#D0D7E2", fontsize=10)
    ax.set_ylabel(ylabel, color="#D0D7E2", fontsize=10)
    ax.tick_params(colors="#C5CDD9", labelsize=9)
    ax.grid(axis="y", linestyle="--", alpha=0.25, color="#8B949E")
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["bottom", "left"]:
        ax.spines[spine].set_color("#30363D")


def plot_genre_distribution(df: pd.DataFrame) -> plt.Figure:
    """Bar chart of movie counts per genre."""
    counts = df["genre"].value_counts()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    bars = ax.bar(counts.index, counts.values, color="#E50914", edgecolor="#FF6B6B", width=0.58)
    style_dark_axes(fig, ax, "Genre-Wise Movie Distribution", "Genre", "Number of Movies")
    plt.xticks(rotation=30, ha="right")

    for bar in bars:
        height = bar.get_height()
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            height + 0.15,
            f"{int(height)}",
            ha="center",
            va="bottom",
            color="#F0F2F6",
            fontsize=9,
            fontweight="bold",
        )

    fig.tight_layout()
    return fig


def plot_ratings_comparison(df: pd.DataFrame) -> plt.Figure:
    """Horizontal bar chart comparing ratings of top movies in the current selection."""
    top_subset = df.sort_values(by="rating", ascending=True).tail(10)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bars = ax.barh(top_subset["title"], top_subset["rating"], color="#F5C518", height=0.6)
    style_dark_axes(fig, ax, "Movie Ratings Comparison (Up to Top 10)", "Rating (out of 10)", "Movie Title")
    ax.set_xlim(0, 10.5)
    ax.grid(axis="x", linestyle="--", alpha=0.25, color="#8B949E")
    ax.grid(axis="y", visible=False)

    for bar in bars:
        width = bar.get_width()
        ax.text(
            width + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.1f}",
            va="center",
            ha="left",
            color="#F0F2F6",
            fontsize=9,
            fontweight="bold",
        )

    fig.tight_layout()
    return fig


def plot_year_releases(df: pd.DataFrame) -> plt.Figure:
    """Line/marker chart of movies released per year."""
    year_counts = df["release_year"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(
        year_counts.index,
        year_counts.values,
        marker="o",
        linewidth=2.2,
        markersize=6,
        color="#38BDF8",
        markerfacecolor="#F5C518",
    )
    style_dark_axes(fig, ax, "Year-Wise Movie Releases", "Release Year", "Movies Released")
    ax.set_yticks(range(0, int(year_counts.max()) + 2))
    fig.tight_layout()
    return fig


# ---------------------------------------------------------
# 5. Page Views
# ---------------------------------------------------------
def render_dashboard(df: pd.DataFrame) -> None:
    """Render main KPI dashboard and quick snapshot."""
    st.subheader("📊 Cinema Overview Dashboard")
    kpis = compute_dashboard_kpis(df)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Movies", kpis["total_movies"])
    col2.metric("Average Rating", f"{kpis['avg_rating']} / 10")
    col3.metric("Highest-Rated Movie", kpis["highest_movie"])
    col4.metric("Most Common Genre", kpis["most_common_genre"])

    st.markdown("---")
    st.markdown("#### Recent & Notable Titles")
    preview_cols = ["movie_id", "title", "genre", "release_year", "rating", "director", "duration"]
    st.dataframe(
        df.sort_values(by="release_year", ascending=False)[preview_cols].head(10).reset_index(drop=True),
        use_container_width=True,
        hide_index=True,
    )


def render_movie_database(df: pd.DataFrame) -> None:
    """Render searchable and filterable movie catalog table."""
    st.subheader("🎞️ Movie Database")

    col_search, col_genre, col_year = st.columns([2, 1.2, 1.3])

    with col_search:
        search_query = st.text_input(
            "Search by Movie Title or Director",
            placeholder="Type e.g. Nolan, Inception, Drama...",
        ).strip()

    genres = ["All"] + sorted(df["genre"].unique().tolist())
    with col_genre:
        selected_genre = st.selectbox("Filter by Genre", genres)

    min_year, max_year = int(df["release_year"].min()), int(df["release_year"].max())
    with col_year:
        if min_year < max_year:
            year_range = st.slider(
                "Release Year Range",
                min_value=min_year,
                max_value=max_year,
                value=(min_year, max_year),
            )
        else:
            year_range = (min_year, max_year)
            st.caption(f"Release Year: {min_year}")

    filtered_df = df[
        (df["release_year"] >= year_range[0]) & (df["release_year"] <= year_range[1])
    ].copy()

    if selected_genre != "All":
        filtered_df = filtered_df[filtered_df["genre"] == selected_genre]

    if search_query:
        q = search_query.lower()
        filtered_df = filtered_df[
            filtered_df["title"].str.lower().str.contains(q, na=False)
            | filtered_df["director"].str.lower().str.contains(q, na=False)
        ]

    st.caption(f"Showing {len(filtered_df)} of {len(df)} movies")

    if filtered_df.empty:
        st.warning("No matching movies found. Try clearing your search text or broadening the filters.")
    else:
        display_cols = ["movie_id", "title", "genre", "release_year", "rating", "director", "duration"]
        st.dataframe(
            filtered_df[display_cols].reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )


def render_movie_analysis(df: pd.DataFrame) -> None:
    """Render statistical metrics, top 5 list, and genre/year breakdowns."""
    st.subheader("📈 Movie Statistical Analysis")

    avg_rating = round(float(df["rating"].mean()), 2)
    highest_row = df.sort_values(by=["rating", "title"], ascending=[False, True]).iloc[0]
    lowest_row = df.sort_values(by=["rating", "title"], ascending=[True, True]).iloc[0]

    c1, c2, c3 = st.columns(3)
    c1.metric("Average Movie Rating", f"{avg_rating} / 10")
    c2.metric("Highest-Rated Movie", f"{highest_row['title']} ({highest_row['rating']})")
    c3.metric("Lowest-Rated Movie", f"{lowest_row['title']} ({lowest_row['rating']})")

    st.markdown("---")
    st.markdown("#### 🏆 Top 5 Highest-Rated Movies")
    st.dataframe(get_top_movies(df, n=5), use_container_width=True, hide_index=True)

    st.markdown("---")
    left_col, right_col = st.columns(2)
    with left_col:
        st.markdown("#### Genre-Wise Movie Count")
        st.dataframe(get_genre_counts(df), use_container_width=True, hide_index=True)

    with right_col:
        st.markdown("#### Year-Wise Movie Distribution")
        st.dataframe(get_year_distribution(df), use_container_width=True, hide_index=True)


def render_data_visualization(df: pd.DataFrame) -> None:
    """Render interactive filter controls and Matplotlib charts."""
    st.subheader("📉 Data Visualization")

    f1, f2 = st.columns(2)
    genre_options = sorted(df["genre"].unique().tolist())
    with f1:
        selected_genres = st.multiselect(
            "Filter Charts by Genre (leave empty for all)",
            options=genre_options,
            default=[],
        )

    min_yr, max_yr = int(df["release_year"].min()), int(df["release_year"].max())
    with f2:
        if min_yr < max_yr:
            selected_years = st.slider(
                "Filter Charts by Release Year",
                min_value=min_yr,
                max_value=max_yr,
                value=(min_yr, max_yr),
            )
        else:
            selected_years = (min_yr, max_yr)

    chart_df = df[
        (df["release_year"] >= selected_years[0]) & (df["release_year"] <= selected_years[1])
    ].copy()

    if selected_genres:
        chart_df = chart_df[chart_df["genre"].isin(selected_genres)]

    if chart_df.empty:
        st.info("No movies match the selected chart filters. Adjust the genre or year range.")
        return

    st.caption(f"Visualizing {len(chart_df)} filtered movie(s)")

    fig_genre = plot_genre_distribution(chart_df)
    st.pyplot(fig_genre, use_container_width=True)
    plt.close(fig_genre)

    st.markdown("---")

    fig_ratings = plot_ratings_comparison(chart_df)
    st.pyplot(fig_ratings, use_container_width=True)
    plt.close(fig_ratings)

    st.markdown("---")

    fig_years = plot_year_releases(chart_df)
    st.pyplot(fig_years, use_container_width=True)
    plt.close(fig_years)


def render_movie_details(df: pd.DataFrame) -> None:
    """Allow user to select a movie and inspect all fields."""
    st.subheader("🎥 Movie Details Inspector")

    movie_labels = [
        f"{row['title']} ({row['release_year']}) — ID #{row['movie_id']}"
        for _, row in df.iterrows()
    ]
    selected_label = st.selectbox("Select a Movie", movie_labels)
    selected_idx = movie_labels.index(selected_label)
    movie = df.iloc[selected_idx]

    st.markdown('<div class="detail-card">', unsafe_allow_html=True)
    st.markdown(f"### {movie['title']}")
    st.markdown(f"**Genre:** `{movie['genre']}` &nbsp;|&nbsp; **Release Year:** `{movie['release_year']}`")

    m1, m2, m3 = st.columns(3)
    m1.metric("Rating", f"{movie['rating']} / 10")
    m2.metric("Duration", f"{movie['duration']} mins")
    m3.metric("Movie ID", movie["movie_id"])

    st.markdown(f"**Director:** {movie['director']}")
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------
# 6. Main Entry Point
# ---------------------------------------------------------
def main() -> None:
    st.markdown(
        """
        <div class="brand-box">
            <p class="brand-title">🎬 Movie Analyzer</p>
            <p class="brand-subtitle">Interactive Cinema Catalog, Rating Analytics & Matplotlib Visualizations</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    dataset_file = Path(__file__).parent / "movies.csv"
    df = load_movie_data(str(dataset_file))

    if df.empty:
        st.error(
            "Dataset `movies.csv` is missing or contains no valid rows. "
            "Please check that `movies.csv` exists in the project folder with valid columns."
        )
        return

    st.sidebar.title("🎬 Navigation")
    page = st.sidebar.radio(
        "Go to section",
        [
            "Dashboard",
            "Movie Database",
            "Movie Analysis",
            "Data Visualization",
            "Movie Details",
        ],
    )
    st.sidebar.markdown("---")
    st.sidebar.caption(f"Dataset loaded: {len(df)} valid movies")

    if page == "Dashboard":
        render_dashboard(df)
    elif page == "Movie Database":
        render_movie_database(df)
    elif page == "Movie Analysis":
        render_movie_analysis(df)
    elif page == "Data Visualization":
        render_data_visualization(df)
    elif page == "Movie Details":
        render_movie_details(df)


if __name__ == "__main__":
    main()