# Smart Produce Grading & Fair Pricing System

An academic prototype that grades produce from an image, suggests a price and market, and saves records.

## Features
- Grade A/B/C using brightness, sharpness and saturation
- Grade-based price recommendation and market comparison
- SQLite records, dashboard and CSV download

## Tech Stack
Python, Streamlit, OpenCV, NumPy, Pandas, Pillow, SQLite

## How to Run
    pip install -r requirements.txt
    streamlit run app.py

## Limitations
Grading is rule-based, not a trained model. Market prices are sample values.
