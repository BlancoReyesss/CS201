# Is There a Pink Tax in Designer Fashion? (Streamlit App)

**Team:** Gabriela Blanco Reyes and Milan Hood

**Live app:** https://blank-app-8vfanchhkvx.streamlit.app/

This is the web app for our DS 201 project. We looked at whether women's designer clothes cost more than men's when you compare the same brand and the same type of item, using data from the luxury store SSENSE.

The data cleaning and analysis are in our other repo: https://github.com/BlancoReyesss/pinkTaxAnalysis. This app reads the results that our notebook saves and shows them.

## What's in this repo

| File / folder | What it is |
|---|---|
| `streamlit_app.py` | The app code. Everything the app shows is in this one file |
| `results/` | Results saved by our analysis notebook. The app reads these files |
| `results/clean_data.csv` | The cleaned data (one row per product, with item type and pink columns added) |
| `results/matched_cells.csv` | Women's vs men's price gap for each brand + item type |
| `results/gap_by_brand.csv` | Median gap for each brand |
| `results/pink_cells.csv` | Pink vs non-pink price gap comparisons |
| `results/classifier_cv.csv` | Scores from our logistic regression model |
| `results/gap_by_item_type.png`, `results/gap_by_brand.png` | Charts shown in the app |
| `ssense_dataset.csv` | The original SSENSE dataset from Kaggle |
| `pyproject.toml`, `uv.lock` | The Python libraries the app needs |

## Key features

- **About the project:** problem statement, info about the data, limitations, and ethical considerations
- **Results summary:** the raw price gap vs the matched gap (same brand and item type), written out in plain words
- **Charts:** price gap by item type and by brand (pink = women's cost more, blue = men's cost more)
- **Brand lookup:** pick a brand and see its women's vs men's prices for each item type
- **Item type comparison:** pick an item type and see a bar chart of the median women's vs men's price
- **Product search:** type any word (like "boots" or "pink") and it finds products with that word in the name using SQL `LIKE '%word%'`
- **Pink vs non-pink:** whether pink items cost more than non-pink ones
- **Model results:** how well a logistic regression model can guess if an item is women's or men's

The app loads the results into a SQLite database and uses SQL queries (`SELECT`, `WHERE`, `COUNT`, `CASE`, `LIKE`) to look things up, like in our class labs.

## How to run it on your own computer

1. Install the libraries:
   ```
   python3 -m pip install streamlit pandas matplotlib
   ```
2. From inside this folder, run:
   ```
   python3 -m streamlit run streamlit_app.py
   ```
3. It opens in your browser at http://localhost:8501
