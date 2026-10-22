# 🎬 Movie Data Explorer

An interactive movie analytics dashboard built using Python, Pandas, Matplotlib, and Streamlit.

Explore movie ratings, revenue, profitability, genres, popularity, and yearly trends through interactive visualizations.

## ✨ Features

- **Overview:** Key metrics, top-revenue movies, and highest-rated movies.
- **Genre Analysis:** Compare genre revenue and average ratings.
- **Profitability Analysis:** Explore estimated movie profits using budget and revenue data.
- **Yearly Trends:** Analyze movie releases and average ratings over time.
- **Popularity vs. Ratings:** Visualize the relationship between movie popularity and audience ratings.
- **Movie Details:** Search movies, explore the filtered dataset, and download results as CSV.
- **Interactive Filters:** Filter movies by genre, minimum rating, release year, and vote count.
- **Dark Cinema Theme:** A dark interface with coordinated chart colors.

## 🛠️ Technologies Used

- Python
- Pandas
- Matplotlib
- Streamlit

## 📂 Project Structure

```text
MovieDashboard/
├── app.py
├── tmdb_5000_movies.csv
├── requirements.txt
├── README.md
└── .streamlit/
    └── config.toml
```

## 🚀 How to Run the Project

### 1. Install Python

Install a compatible Python version if you do not already have one.

### 2. Download the project

Download or clone this repository and open its folder in a terminal.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the dashboard

```bash
streamlit run app.py
```

Streamlit will provide a local URL that you can open in your browser.

## 📊 Dataset

This project uses the TMDB 5000 Movie Dataset.

The dashboard analyzes movie metadata, genres, ratings, popularity, budgets, and revenue. Budget and revenue are displayed in USD.

**Note:** Estimated profit is calculated as revenue minus budget. It does not account for marketing, distribution, taxes, or other costs, so it is not the same as actual studio profit.

## 🎯 Project Goal

This project demonstrates practical skills in data cleaning, exploratory data analysis, data visualization, filtering, and building interactive dashboards with Python.

## 👨‍💻 Author

Add your name and GitHub profile here.
