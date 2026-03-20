import pandas as pd
from utils import split_data
from task1_restock import recommend_restock
from task2_actions import generate_actions

def main():
    df = pd.read_csv("data.csv")
    df["date"] = pd.to_datetime(df["date"])

    train, test = split_data(df)

    # Task 1
    restock_df = recommend_restock(test)
    restock_df.to_csv("task1_output.csv", index=False)

    # Task 2
    actions_df = generate_actions(test)
    actions_df.to_csv("task2_output.csv", index=False)

    print("✅ All tasks completed.")

if __name__ == "__main__":
    main()