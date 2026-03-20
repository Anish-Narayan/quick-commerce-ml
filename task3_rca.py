import pandas as pd
import requests
import streamlit as st
import time

# ---------------- CONFIG ---------------- #

MODEL = "google/gemma-2b-it"
API_URL = f"https://router.huggingface.co/models/{MODEL}"

HEADERS = {
    "Authorization": "Bearer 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"
}


# ---------------- FALLBACK LOGIC ---------------- #

def rule_based_rca(question, df):
    if df.empty:
        return "No data available."

    scores = {}

    oos_rate = df["OOS_darkstores"].mean()
    price_gap = (df["discounted_selling_price"] - df["benchmark_selling_price"]).mean()
    demand_gap = df["total_orders"].mean() - df["units_sold_l30d_drr"].mean()
    expired = df["expired_pos"].sum()
    doh = df["doh"].mean()
    lead = df["average_lead_time"].mean()

    # 🎯 STOCK ISSUE SCORE
    if oos_rate > 0.3:
        scores["Stockout issue"] = oos_rate * 2
    elif oos_rate > 0.1:
        scores["Moderate stock issue"] = oos_rate

    # 🎯 COVERAGE ISSUE
    if doh < lead:
        scores["Insufficient stock coverage"] = (lead - doh)

    # 🎯 PRICING ISSUE
    if price_gap > 0:
        scores["Overpriced vs competitors"] = price_gap

    # 🎯 DEMAND ISSUE
    if demand_gap < 0:
        scores["Demand drop"] = abs(demand_gap)

    # 🎯 SUPPLY ISSUE
    if expired > 0:
        scores["Supply chain issue"] = expired

    if not scores:
        return "No major operational issues detected."

    # 🔥 Pick TOP 1 cause
    top_issue = max(scores, key=scores.get)

    # 🎯 Map to explanation
    explanations = {
        "Stockout issue": "High stockout levels across stores are the primary cause of lost sales.",
        "Moderate stock issue": "Stock availability issues are impacting performance.",
        "Insufficient stock coverage": "Stock levels are insufficient relative to lead time, risking outages.",
        "Overpriced vs competitors": "Product is priced higher than competitors, reducing demand.",
        "Demand drop": "Demand has declined compared to historical trends.",
        "Supply chain issue": "Supply chain inefficiencies (expired POs) are affecting availability."
    }

    return explanations[top_issue]
# ---------------- LLM FUNCTION ---------------- #

def ask_llm(question, context, df):
    prompt = f"""
You are a business analyst.

Answer concisely using the data.

Question: {question}
Data: {context}
"""

    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 120,
            "temperature": 0.3
        }
    }

    try:
        response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=20)

        if response.status_code != 200:
            raise Exception(f"HTTP {response.status_code}")

        result = response.json()

        if isinstance(result, list):
            return result[0].get("generated_text", "").strip()

        raise Exception("Invalid response")

    except Exception:
        # 🔥 FALLBACK (never fail)
        return rule_based_rca(question, df)


# ---------------- CONTEXT ---------------- #

def build_context(df):
    if df.empty:
        return "No data available."

    return f"""
Avg Orders: {df['total_orders'].mean():.2f}
DOH: {df['doh'].mean():.2f}
Lead Time: {df['average_lead_time'].mean():.2f}
OOS: {df['OOS_darkstores'].mean():.2f}
Price Gap: {(df['discounted_selling_price'] - df['benchmark_selling_price']).mean():.2f}
Expired POs: {df['expired_pos'].sum()}
"""


# ---------------- STREAMLIT ---------------- #

def run_app(df):
    st.title("📊 Quick Commerce RCA Tool")

    city = st.selectbox("City", sorted(df["city_name"].unique()))
    product = st.selectbox("Product", sorted(df["product_name"].unique()))

    question = st.selectbox("Question", [
        "Why did sales drop?",
        "Which products are at risk of stockout?",
        "Where are we overpriced?",
        "Which supply issues exist?",
        "What should I prioritize today?"
    ])

    if st.button("Analyze"):
        subset = df[
            (df["city_name"] == city) &
            (df["product_name"] == product)
        ]

        context = build_context(subset)

        st.subheader("Data Summary")
        st.code(context)

        answer = ask_llm(question, context, subset)

        st.subheader("Insight")
        st.success(answer)


# ---------------- MAIN ---------------- #

if __name__ == "__main__":
    df = pd.read_csv("data.csv")
    df["date"] = pd.to_datetime(df["date"])

    run_app(df)