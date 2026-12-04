# Is There a "Pink Tax" in Designer Fashion?
# Streamlit app by Gabriela Blanco Reyes and Milan Hood
#
# The data cleaning and analysis happen in our other repo (pinkTaxAnalysis notebook).
# The notebook saves its results in the results folder, and this app reads those files.
# We put the results into a SQLite database so we can look things up with SQL, like in our labs.
#
# Run locally: streamlit run streamlit_app.py

import sqlite3

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

# hide the buttons that pop up when you hover over tables, charts, and images
st.markdown("<style>[data-testid='stElementToolbar'] {display: none;}</style>", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Load the data and set up the database
# ---------------------------------------------------------------
data = pd.read_csv("results/clean_data.csv")         # cleaned products (one row per item)
matched = pd.read_csv("results/matched_cells.csv")   # women's vs men's gap for each brand + item type
pink = pd.read_csv("results/pink_cells.csv")         # pink vs non-pink gap for each brand + item type
models = pd.read_csv("results/classifier_cv.csv")    # logistic regression scores

# create a database in memory and add each table to it
connection = sqlite3.connect(":memory:")
data.to_sql("products", connection, index=False)
matched.to_sql("matched", connection, index=False)
pink.to_sql("pink", connection, index=False)

# create a cursor object to execute SQL commands
cursor = connection.cursor()


def run_query(sql_query, values=()):
    """
    Runs a SQL query and returns the results as a table (same idea as display_results in our labs)
    """
    cursor.execute(sql_query, values)
    headers = [desc[0] for desc in cursor.description]
    rows = cursor.fetchall()
    return pd.DataFrame(rows, columns=headers)


# ---------------------------------------------------------------
# Title and team
# ---------------------------------------------------------------
st.title("Is There a Pink Tax in Designer Fashion?", anchor=False)
st.write("**Team:** Gabriela Blanco Reyes and Milan Hood")

# ---------------------------------------------------------------
# Problem statement
# ---------------------------------------------------------------
st.header("Problem Statement", anchor=False)
st.write(
    "You've probably heard of the pink tax, when products made for women cost more than the same thing "
    "made for men, like razors or shampoo. We wanted to know if that also happens with designer clothes. "
    "If a brand sells the same kind of item in both its women's and men's sections, is the women's one "
    "more expensive? We also looked at whether pink items cost more than items that aren't pink."
)

# ---------------------------------------------------------------
# Data source
# ---------------------------------------------------------------
st.header("Data Source", anchor=False)

# count products, brands, and women's items with SQL
cursor.execute("SELECT COUNT(*) FROM products;")
total_products = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(DISTINCT brand) FROM products;")
total_brands = cursor.fetchone()[0]

cursor.execute("SELECT COUNT(*) FROM products WHERE gender = 'women';")
total_women = cursor.fetchone()[0]

st.write(
    f"Our data is the SSENSE Fashion Dataset from Kaggle (2023). SSENSE is an online luxury fashion store. "
    f"After cleaning, we had {total_products} products from {total_brands} brands, and "
    f"{total_women} of them were from the women's section."
)
st.write(
    "Each product has a brand, a name, a price in US dollars, and whether it's listed under women's or "
    "men's. The dataset doesn't say what type of item something is, so we figured that out from the "
    "product name (for example, if the name says \"sneaker,\" it goes in sneakers). We did the same thing "
    "for pink, counting an item as pink if its name says pink, rose, blush, or fuchsia."
)

st.write("**A few rows from the data:**")
st.table(run_query("SELECT brand, name, price, gender, category FROM products LIMIT 10;"))

st.subheader("Limitations", anchor=False)
st.write(
    "This is only one store at one point in time, so we can't say our results are true for all of "
    "fashion. We also don't know what the items are made of or how much they cost to make, and that "
    "could explain some of the price differences. Since our item types and pink labels come from words "
    "in the product names, some items ended up in the wrong group or no group at all, and a lot of pink "
    "items probably don't say \"pink\" in the name."
)

st.subheader("Ethical Considerations", anchor=False)
st.write(
    "Finding a price gap doesn't mean a brand is charging women more on purpose. It's a pattern, not "
    "proof. The data also only has two options, women's and men's, because that's how SSENSE organizes "
    "its site, which leaves out unisex items and people who don't shop by those labels. Some brands only "
    "have a few matching items, so we tried not to call out specific brands based on small numbers. The "
    "data was already public on Kaggle, and we only used it for this class."
)

# ---------------------------------------------------------------
# How we analyzed it
# ---------------------------------------------------------------
st.header("How We Analyzed It", anchor=False)
st.write(
    "First we cleaned the data. We removed products with missing or zero prices, fixed brand names that "
    "were spelled differently, kept only women's and men's items, and dropped duplicates. Then we "
    "compared prices a few different ways:"
)
st.write("- **Raw gap:** the median price of all women's items vs all men's items")
st.write("- **Matched gap:** same brand and same item type (at least 3 items on each side), "
         "so we're only comparing things that are actually similar")
st.write("- **Pink vs not pink:** within the same brand, item type, and section")
st.write("- **Regression:** checks if the women's label still affects price once brand and item type "
         "are taken into account")
st.write("- **Logistic regression model:** tries to guess if an item is women's or men's, "
         "to see if knowing the price helps it guess")

# ---------------------------------------------------------------
# Results
# ---------------------------------------------------------------
st.header("Results", anchor=False)

# SQLite doesn't have a MEDIAN function, so we use pandas for the medians
women_median = data[data["gender"] == "women"]["price"].median()
men_median = data[data["gender"] == "men"]["price"].median()
raw_gap = round((women_median / men_median - 1) * 100, 1)
matched_gap = round(matched["gap_pct"].median(), 1)

# pick the sentence that matches which way the matched gap goes
if matched_gap > 1:
    meaning = "so women's items still cost more even when we compare the same kinds of things."
elif matched_gap < -1:
    meaning = "so when we compare the same kinds of things, men's items actually cost more."
else:
    meaning = "so when we compare the same kinds of things, prices are basically the same."

st.write(
    f"Looking at everything, the median women's item costs ${round(women_median)} and the median men's "
    f"item costs ${round(men_median)} (a {raw_gap}% difference). But when we only compare the same brand "
    f"and item type, the median gap is {matched_gap}% across {len(matched)} pairs, {meaning}"
)

# count how many matched pairs go each way
cursor.execute("SELECT COUNT(*) FROM matched WHERE direction = 'women_more';")
women_more = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM matched WHERE direction = 'men_more';")
men_more = cursor.fetchone()[0]
st.write(f"Women's items cost more in {women_more} pairs, and men's items cost more in {men_more} pairs.")

st.subheader("Gap by item type", anchor=False)
st.image("results/gap_by_item_type.png")
st.caption("Pink bars mean women's cost more, blue bars mean men's cost more.")

st.subheader("Gap by brand", anchor=False)
st.image("results/gap_by_brand.png")

# ---------------------------------------------------------------
# Explore: look up a brand
# ---------------------------------------------------------------
st.header("Explore the Data", anchor=False)

st.subheader("Look up a brand", anchor=False)
brand_list = run_query("SELECT DISTINCT brand FROM matched ORDER BY brand;")["brand"]
brand_pick = st.selectbox("Pick a brand", brand_list)

# use CASE to turn the direction codes into readable labels
brand_query = """
SELECT category, median_women, median_men, ROUND(gap_pct, 1) AS gap_pct,
    CASE
        WHEN direction = 'women_more' THEN 'Higher for women'
        WHEN direction = 'men_more' THEN 'Higher for men'
        ELSE 'Same'
    END AS result
FROM matched
WHERE brand = ?
ORDER BY gap_pct DESC;
"""
st.table(run_query(brand_query, (brand_pick,)))

# ---------------------------------------------------------------
# Explore: compare one item type
# ---------------------------------------------------------------
st.subheader("Compare one item type", anchor=False)
category_list = run_query("SELECT DISTINCT category FROM products WHERE category != 'other' ORDER BY category;")
category_pick = st.selectbox("Pick an item type", category_list["category"])

category_women = data[(data["category"] == category_pick) & (data["gender"] == "women")]["price"].median()
category_men = data[(data["category"] == category_pick) & (data["gender"] == "men")]["price"].median()
# plain matplotlib bar chart (no hover features)
fig, ax = plt.subplots(figsize=(5, 3))
ax.bar(["women", "men"], [category_women, category_men], color=["#c2185b", "#2f6fba"])
ax.set_ylabel("Median price ($)")
ax.set_title(f"Median price of {category_pick}")
st.pyplot(fig)

# ---------------------------------------------------------------
# Explore: search product names with LIKE
# ---------------------------------------------------------------
st.subheader("Search for a product", anchor=False)
search_word = st.text_input("Type a word (for example: boots, pink, cardigan)")

if search_word:
    search_query = """
    SELECT brand, name, gender, price
    FROM products
    WHERE name LIKE ?
    ORDER BY price DESC
    LIMIT 20;
    """
    # the % on each side means the word can be anywhere in the name
    st.table(run_query(search_query, ("%" + search_word + "%",)))

# ---------------------------------------------------------------
# Pink vs non-pink
# ---------------------------------------------------------------
st.header("Do Pink Items Cost More?", anchor=False)
pink_gap = round(pink["gap_pct"].median(), 1)

cursor.execute("SELECT COUNT(*) FROM pink WHERE direction = 'pink_more';")
pink_more = cursor.fetchone()[0]
cursor.execute("SELECT COUNT(*) FROM pink WHERE direction = 'pink_less';")
pink_less = cursor.fetchone()[0]

st.write(
    f"We compared pink and non-pink items within the same brand, item type, and section. "
    f"The median gap is {pink_gap}% across {len(pink)} comparisons. Pink cost more in {pink_more} "
    f"comparisons and less in {pink_less}. There aren't many pink items, so these numbers are based "
    f"on small groups."
)

pink_query = """
SELECT brand, category, gender, median_pink, median_other, ROUND(gap_pct, 1) AS gap_pct
FROM pink
ORDER BY gap_pct DESC;
"""
st.table(run_query(pink_query))

# ---------------------------------------------------------------
# Model results
# ---------------------------------------------------------------
st.header("Model Results", anchor=False)
st.write(
    "We trained a logistic regression model with 5-fold cross-validation using different sets of "
    "features. If adding price doesn't raise the score much, then price doesn't tell us much about "
    "whether an item is women's or men's once we already know the brand and item type."
)
st.table(models.round(3))
st.caption("AUC goes from 0.5 (guessing) to 1 (perfect). Product names often have gendered words "
           "like \"skirt\" or \"blouse\", so the models that use names score higher partly because of that.")

# always close the connection when finished
connection.close()
