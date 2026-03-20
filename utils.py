import pandas as pd
import numpy as np

def compute_current_stock(df):
    """
    In Quick Commerce, darkstore stock is the priority for availability.
    Warehouse stock is considered 'pipeline' but not immediately purchasable.
    """
    return df["stock_at_darkstores"].fillna(0)

def compute_adjusted_drr(df):
    """
    Calculates a 'Smooth' Daily Run Rate. 
    Prevents over-reacting to a single-day spike while capturing recent trends.
    """
    # Use L30D as baseline, but adjust if today's orders are significantly higher
    baseline = df["units_sold_l30d_drr"].replace(0, 0.1)
    momentum = (df["total_orders"] / baseline).clip(0.8, 1.5)
    return df["units_sold_l30d_drr"] * momentum

def split_data(df):
    df["date"] = pd.to_datetime(df["date"])
    train = df[df["date"] <= "2025-10-17"].copy()
    test = df[df["date"] >= "2025-10-18"].copy()
    return train, test