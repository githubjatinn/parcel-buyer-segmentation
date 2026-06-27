# Parcl Buyer Segmentation & Investment Profiling

Machine Learning based Buyer Segmentation for Real Estate Market Intelligence

## Project Overview
This project applies K-Means and Hierarchical Clustering to segment 2,000 real estate buyers into 4 distinct profiles using client and property transaction data.

## Buyer Segments Identified
- Corporate Buyers (30.8%)
- First-Time Buyers (24.3%)
- Luxury Investors (22.9%)
- Global Investors (22.1%)

## Tech Stack
- Python, Pandas, NumPy
- Scikit-learn (KMeans, AgglomerativeClustering)
- Streamlit (Dashboard)
- Plotly (Interactive Charts)

## Files
- pipeline.py - ML pipeline (cleaning, encoding, clustering)
- app.py - Streamlit dashboard
- data/ - Client and property datasets
- outputs/ - Segmented data and plots
- models/ - Saved KMeans model and scaler

## How to Run
pip install -r requirements.txt
py pipeline.py
streamlit run app.py

## Internship
Unified Mentor | Parcl Co. Limited | June 2026