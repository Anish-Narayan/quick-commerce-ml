import pandas as pd
import requests
import streamlit as st
import numpy as np

# ---------------- CONFIG (As per your request) ---------------- #

MODEL = "google/gemma-2b-it"
API_URL = f"https://router.huggingface.co/models/{MODEL}"
HEADERS = {
    "Authorization": "Bearer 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"
}

# ---------------- FALLBACK LOGIC ---------------- #

def rule_based_rca(df_subset):
    """
    Deterministic logic to ensure the user always gets an answer 
    even if the API is down or the token expires.
    """
    if df_subset.empty:
        return "No data available for this selection."

    # Get the latest state
    latest = df_subset.iloc[-1]
    
    # Check for OOS (Stockout)
    if latest["OOS_darkstores"] > 0.2: # More than 20% stores OOS
        return "Insight: Sales are likely down due to high Stockouts (OOS) at darkstores. Inventory is not reaching the customer."
    
    # Check for Pricing issues
    price_gap = latest["discounted_selling_price"] - latest["benchmark_selling_price"]
    if price_gap > 0:
        return f"Insight: You are currently priced {price_gap:.2f} units higher than competitors, which is driving customers away."
    
    # Check for Lead Time/DOH issues
    if latest["doh"] < latest["average_lead_time"]:
        return "Insight: Stock coverage (DOH) is lower than Lead Time. You are at high risk of a complete stockout soon."

    return "Insight: Metrics appear stable. Check for external factors like seasonality or marketing changes."

# ---------------- LLM FUNCTION ---------------- #

def ask_llm(question, context):
    """
    Sends the business context and question to Google Gemma-2b-it.
    """
    prompt = f"""
<start_of_turn>user
You are a Senior Quick Commerce Business Analyst. 
Analyze the following data and answer the question concisely (max 2 sentences).

Data:
{context}

Question: {question}
<end_of_turn>
<start_of_turn>model
"""

    payload = {
        "inputs": prompt,
        "parameters": {
            "max_new_tokens": 100,
            "temperature": 0.2, # Low temperature for factual consistency
            "return_full_text": False
        }
    }

    try:
        response = requests.post(API_URL, headers=HEADERS, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            # Handle list response from Hugging Face
            if isinstance(result, list) and len(result) > 0:
                return result[0].get("generated_text", "").strip()
            return result.get("generated_text", "").strip()
        else:
            return None # Trigger fallback
    except Exception:
        return None # Trigger fallback

# ---------------- CONTEXT BUILDER ---------------- #

def build_context(df_subset):
    if df_subset.empty:
        return "No data."

    # Get the most recent record
    latest = df_subset.iloc[-1]
    
    context = (
        f"- Product: {latest['product_name']} in {latest['city_name']}\n"
        f"- Current Stock: {latest['stock_at_darkstores']} units\n"
        f"- Days of Hand (DOH): {latest['doh']:.1f} days\n"
        f"- Lead Time: {latest['average_lead_time']} days\n"
        f"- OOS Rate: {latest['OOS_darkstores']*100:.1f}%\n"
        f"- Our Price: {latest['discounted_selling_price']}\n"
        f"- Competitor Price: {latest['benchmark_selling_price']}\n"
        f"- Expired POs: {latest['expired_pos']}"
    )
    return context

# ---------------- STREAMLIT UI ---------------- #

def run_app():
    st.set_page_config(page_title="Quick Commerce RCA Tool", layout="wide")
    st.title("📊 Root Cause Analysis (LLM + Rules)")
    st.markdown("Analyze performance issues for specific products and cities.")

    # Load Data
    try:
        df = pd.read_csv("data.csv")
        df["date"] = pd.to_datetime(df["date"])
    except Exception as e:
        st.error(f"Could not load data.csv: {e}")
        return

    # Sidebar Filters
    st.sidebar.header("Filters")
    selected_city = st.sidebar.selectbox("Select City", sorted(df["city_name"].unique()))
    selected_product = st.sidebar.selectbox("Select Product", sorted(df["product_name"].unique()))

    # Filtered Data
    subset = df[(df["city_name"] == selected_city) & (df["product_name"] == selected_product)]

    # Question Selection
    question = st.selectbox("What would you like to know?", [
        "Why did sales drop for this product?",
        "Are we at risk of running out of stock?",
        "How is our pricing affecting performance?",
        "Are there any supply chain bottlenecks?",
        "What should be my #1 priority for this product?"
    ])

    if st.button("Generate Insight"):
        with st.spinner("Analyzing data..."):
            # 1. Build Context
            context = build_context(subset)
            
            # 2. Get LLM Answer
            answer = ask_llm(question, context)
            
            # 3. If LLM Fails or returns empty, use Rule-based fallback
            if not answer or len(answer) < 5:
                st.warning("⚠️ LLM API unavailable. Using Rule-Based Fallback Engine.")
                answer = rule_based_rca(subset)

            # Display Results
            st.subheader("Actionable Insight")
            st.success(answer)

            # Show Data Evidence
            st.subheader("Data Summary (Last 7 Days)")
            st.dataframe(subset.tail(7)[["date", "total_orders", "OOS_darkstores", "doh", "discounted_selling_price"]])

if __name__ == "__main__":
    run_app()