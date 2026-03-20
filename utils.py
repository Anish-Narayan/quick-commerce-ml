import pandas as pd

def compute_current_stock(df):
    return df["stock_at_darkstores"] + df["stock_at_warehouses"]

def compute_adjusted_drr(df):
    avg = df["units_sold_l30d_drr"].replace(0, 1)
    trend = df["total_orders"] / avg
    trend = trend.clip(0.5, 2)  # avoid extreme spikes
    return df["units_sold_l30d_drr"] * trend

def split_data(df):
    train = df[df["date"] <= "2025-10-17"]
    test = df[df["date"] >= "2025-10-18"]
    return train, test