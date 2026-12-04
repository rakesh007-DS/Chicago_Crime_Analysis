# Chicago Crime Analysis

## Project Objective

This project analyzes recorded crimes in Chicago using Python,
statistical analysis, data visualization, machine learning and
time-series forecasting.

## Dataset

Source: [Chicago Data Portal](https://data.cityofchicago.org/)

- File: chicago_crimes.csv
- Total records: 230,296
- Start date: November 26, 2025
- End date: November 25, 2026

All team members use the same CSV file available in this repository
to ensure consistent and reproducible results.

## Technologies

- Python
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Scikit-learn
- Folium
- Prophet
- Dash
- Jupyter Notebook

## Team Members and Responsibilities

| Team Member | Responsibilities |
|---|---|
| Rakesh PALLEPOGU | Crime data grouping, statistical analysis, visualizations, K-Means clustering and GitHub repository management. |
| Mahij Khantilgiri GOSAI | Spatial clustering, K-Means, OPTICS, crime hotspot mapping and Apriori association rules. |
| Russine POUELMO NGONDIA | Exploratory Data Analysis, Prophet forecasting and final notebook integration. |
| Dinh Chi NGUYEN | Weather data integration, weather-related crime analysis and interactive Dash dashboard. |

## Four Main Analyses

### 1. Statistical Crime Analysis

- Data cleaning and preprocessing
- Crime type distribution
- Hourly, daily and monthly crime patterns
- Arrest rate analysis
- Geographical crime distribution

### 2. Spatial Clustering and Association Rules

- K-Means clustering
- OPTICS clustering
- Silhouette Score evaluation
- Identification of crime hotspots
- Apriori association rule mining
- Interactive geographical maps

### 3. Time-Series Analysis and Forecasting

- Historical crime trends
- Temporal patterns and seasonality
- Crime count forecasting using Prophet

### 4. Weather Analysis and Interactive Dashboard

- External weather data integration
- Analysis of relationships between weather and crime
- Interactive visualization using Dash

## Repository Structure

- Chicago_Crimes.ipynb: Current analysis notebook
- chicago_crimes.csv: Shared crime dataset
- requirements.txt: Python dependencies
- results/: Exported analytical results
- chicago_crime_clusters.html: Interactive cluster map
- chicago_crime_heatmap.html: Interactive crime heatmap

Additional team analyses will be integrated into the final project.

## How to Run

1. Clone the repository:

   git clone https://github.com/rakesh007-DS/Chicago_Crime_Analysis.git

2. Enter the project directory:

   cd Chicago_Crime_Analysis

3. Install the required libraries:

   pip install -r requirements.txt

4. Launch Jupyter Notebook:

   jupyter notebook

5. Open Chicago_Crimes.ipynb and select Run All.

The shared CSV is already included in the repository.

## Limitations

The analysis is based on recorded crime incidents and may not
represent all crimes that occurred.

The midnight crime peak may be influenced by incidents with
unknown or approximate occurrence times recorded at 00:00.

Prophet forecasts aggregate crime counts based on historical
patterns. These forecasts are estimates, not guarantees, and
do not predict individual crimes or individual crime risk.

