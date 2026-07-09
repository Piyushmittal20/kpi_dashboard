"""
generate_data.py
Generates a synthetic business dataset used by the KPI Dashboard.
Run this once before starting the app: python generate_data.py
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

random.seed(42)
np.random.seed(42)

# ---------- CONFIG ----------
N_ROWS = 600
START_DATE = datetime(2025, 1, 1)
REGIONS = ["North", "South", "East", "West", "Central"]
PRODUCTS = ["Electro Pro X1", "Electro Lite", "Electro Max", "Electro Mini", "Electro Ultra"]
CHANNELS = ["Online", "Retail Store", "Partner", "Marketplace"]

POSITIVE_COMMENTS = [
    "Absolutely love this product, works perfectly!",
    "Great quality and fast delivery, highly recommend.",
    "Customer support was very helpful and quick.",
    "Excellent value for money, will buy again.",
    "The build quality exceeded my expectations.",
    "Super easy to set up and use, very satisfied.",
    "Best purchase I made this year, five stars.",
    "Amazing experience from order to delivery.",
]

NEUTRAL_COMMENTS = [
    "The product is okay, does what it says.",
    "Delivery took a bit longer than expected.",
    "It's decent for the price, nothing special.",
    "Packaging was fine, product works as described.",
    "Average experience overall, no major issues.",
]

NEGATIVE_COMMENTS = [
    "Very disappointed, the product stopped working in a week.",
    "Customer service was slow and unhelpful.",
    "Not worth the price, quality feels cheap.",
    "Delivery was delayed by two weeks, frustrating experience.",
    "The product arrived damaged and support was unresponsive.",
    "Would not recommend, had a lot of issues.",
]

rows = []
for i in range(N_ROWS):
    order_date = START_DATE + timedelta(days=random.randint(0, 364))
    region = random.choice(REGIONS)
    product = random.choice(PRODUCTS)
    channel = random.choice(CHANNELS)

    unit_price = round(random.uniform(499, 4999), 2)
    quantity = random.randint(1, 12)
    revenue = round(unit_price * quantity, 2)
    cost = round(revenue * random.uniform(0.55, 0.75), 2)
    profit = round(revenue - cost, 2)

    # Sentiment source text — weighted so overall sentiment trends positive
    sentiment_bucket = random.choices(
        ["pos", "neu", "neg"], weights=[0.55, 0.25, 0.20], k=1
    )[0]
    if sentiment_bucket == "pos":
        feedback = random.choice(POSITIVE_COMMENTS)
    elif sentiment_bucket == "neu":
        feedback = random.choice(NEUTRAL_COMMENTS)
    else:
        feedback = random.choice(NEGATIVE_COMMENTS)

    customer_satisfaction = random.randint(1, 5)

    rows.append(
        {
            "order_id": f"ORD{10000 + i}",
            "order_date": order_date.strftime("%Y-%m-%d"),
            "region": region,
            "product": product,
            "channel": channel,
            "unit_price": unit_price,
            "quantity": quantity,
            "revenue": revenue,
            "cost": cost,
            "profit": profit,
            "customer_satisfaction": customer_satisfaction,
            "customer_feedback": feedback,
        }
    )

df = pd.DataFrame(rows)
df.sort_values("order_date", inplace=True)
df.to_csv("data/sample_data.csv", index=False)
print(f"Generated data/sample_data.csv with {len(df)} rows.")
