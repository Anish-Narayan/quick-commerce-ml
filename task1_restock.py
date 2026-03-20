import pandas as pd
import numpy as np
from utils import compute_current_stock, compute_adjusted_drr

def recommend_restock(df, buffer_pct=0.3):
    df = df.copy()
    
    # 1. Setup Metrics
    df["current_stock"] = compute_current_stock(df)
    df["adjusted_drr"] = compute_adjusted_drr(df)
    
    # 2. Target Stock Calculation
    # Target = (Demand during Lead Time) + (Safety Buffer)
    # Lead time is in days.
    df["target_stock"] = (df["adjusted_drr"] * df["average_lead_time"]) * (1 + buffer_pct)
    
    # 3. Decision Logic (Vectorized)
    # Only restock if Days of Hand (DOH) is less than or equal to Lead Time
    df["recommended_restock_qty"] = np.where(
        df["doh"] <= df["average_lead_time"],
        (df["target_stock"] - df["current_stock"]).clip(lower=0),
        0
    )
    
    # Round to nearest integer (can't order half a pack)
    df["recommended_restock_qty"] = df["recommended_restock_qty"].round().astype(int)
    
    return df[[
        "date", "city_name", "product_name", 
        "current_stock", "doh", "recommended_restock_qty"
    ]]