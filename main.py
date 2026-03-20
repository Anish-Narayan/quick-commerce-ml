import pandas as pd
from utils import split_data
from task1_restock import recommend_restock
from task2_actions import generate_actions

def main():
    print("🚀 Starting Quick Commerce Pipeline...")
    
    # 1. Load Data
    try:
        df = pd.read_csv("data.csv")
    except FileNotFoundError:
        print("❌ Error: 'data.csv' not found.")
        return

    # 2. Split into Train/Test
    train, test = split_data(df)
    
    # 3. Execute Task 1: Restock Predictions
    print("📦 Running Task 1: Restock Predictions...")
    restock_results = recommend_restock(test)
    restock_results.to_csv("task1_output.csv", index=False)
    
    # 4. Execute Task 2: Action Suggestions
    print("📋 Running Task 2: Action Suggestions...")
    action_results = generate_actions(test)
    action_results.to_csv("task2_output.csv", index=False)
    
    print("✅ Success! Outputs saved to task1_output.csv and task2_output.csv.")

if __name__ == "__main__":
    main()