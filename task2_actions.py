import pandas as pd
import numpy as np

def generate_actions(df):
    df = df.copy()
    
    # Define business rules and priorities
    # Higher priority conditions should come first
    conditions = [
        (df["doh"] < df["average_lead_time"] * 0.5), # Critical Stockout
        (df["doh"] < df["average_lead_time"]),       # Impending Stockout
        (df["expired_pos"] > 0),                     # Supply Chain Failure
        (df["discounted_selling_price"] > df["benchmark_selling_price"]), # Pricing Gap
        (df["doh"] > df["average_lead_time"] * 4)    # Overstock
    ]
    
    actions = [
        "Urgent Restock", 
        "Plan Replenishment", 
        "Investigate PO Expiry", 
        "Competitive Price Drop", 
        "Liquidate/Reduce Intake"
    ]
    
    reasons = [
        "Stock will run out in <50% of lead time.",
        "Stock levels insufficient to cover lead time gap.",
        "POs are expiring unfulfilled; check darkstore intake.",
        "Currently priced higher than market benchmark.",
        "Excessive stock holding; capital is blocked."
    ]
    
    priorities = ["High", "Medium", "Medium", "Low", "Low"]
    
    df["suggested_action"] = np.select(conditions, actions, default="No Action Needed")
    df["reason"] = np.select(conditions, reasons, default="")
    df["priority"] = np.select(conditions, priorities, default="Low")
    df["action_flag"] = np.where(df["suggested_action"] == "No Action Needed", 0, 1)
    
    return df[[
        "date", "city_name", "product_name", 
        "action_flag", "suggested_action", "reason", "priority"
    ]]