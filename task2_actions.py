import pandas as pd

def generate_actions(df):
    df = df.copy()
    rows = []

    for _, row in df.iterrows():
        action_flag = 0
        action = "None"
        reason = ""
        priority = "Low"

        if row["doh"] < row["average_lead_time"] * 0.5:
            action_flag = 1
            action = "Urgent Restock"
            reason = "Stock will run out before replenishment arrives"
            priority = "High"

        elif row["doh"] < row["average_lead_time"]:
            action_flag = 1
            action = "Plan Replenishment"
            reason = "Stock insufficient for lead time"
            priority = "Medium"

        elif row["doh"] > row["average_lead_time"] * 2:
            action_flag = 1
            action = "Reduce Inventory"
            reason = "Excess stock blocking capital"

        elif row["discounted_selling_price"] > row["benchmark_selling_price"]:
            action_flag = 1
            action = "Adjust Pricing"
            reason = "Higher than competitor price"

        elif row["expired_pos"] > 0:
            action_flag = 1
            action = "Fix Supply Chain"
            reason = "Purchase orders expiring"

        rows.append([
            row["date"], row["city_name"], row["product_name"],
            action_flag, action, reason, priority
        ])

    return pd.DataFrame(rows, columns=[
        "date", "city_name", "product_name",
        "action_flag", "suggested_action", "reason", "priority"
    ])