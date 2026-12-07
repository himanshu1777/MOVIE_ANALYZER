# Movie Analyzer

A beginner-friendly **Movie Analyzer** web application built with **Python, Streamlit, Pandas, and Matplotlib** using a local **CSV** dataset (`movies.csv`). Designed as a Diploma Computer Science Engineering minor project.

## Features
- **Dashboard:** Live KPI cards showing total movies, average rating, highest-rated movie, and most common genre.
- **Movie Database:** Search by title or director, filter by genre and release year range, and handle empty results safely.
- **Movie Analysis:** Average rating, highest- and lowest-rated movies, Top 5 highest-rated movies, genre-wise counts, and year-wise distribution.
- **Data Visualization:** Matplotlib charts for genre distribution, movie ratings comparison, and year-wise releases with live filter controls.
- **Movie Details:** Detailed view for any selected movie including ID, title, genre, release year, rating, director, and duration.

## Setup & Run
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
source venv/bin/activate

pip install -r requirements.txt
streamlit run app.py