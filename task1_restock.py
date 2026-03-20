import pandas as pd
from utils import compute_current_stock, compute_adjusted_drr

BUFFER = 0.3  # tune this

def recommend_restock(df):
    df = df.copy()

    df["current_stock"] = compute_current_stock(df)
    df["adjusted_drr"] = compute_adjusted_drr(df)

    def calc(row):
        if row["doh"] > row["average_lead_time"]:
            return 0

        target = row["adjusted_drr"] * row["average_lead_time"] * (1 + BUFFER)
        return max(0, int(target - row["current_stock"]))

    df["recommended_restock_qty"] = df.apply(calc, axis=1)

    return df[[
        "date", "city_name", "product_name",
        "current_stock", "doh", "recommended_restock_qty"
    ]]