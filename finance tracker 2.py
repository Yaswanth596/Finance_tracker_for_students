import pandas as pd
import matplotlib.pyplot as plt

# Sample data
data = {
    "Month": ["January", "February", "March", "April"],
    "Studies": [200, 150, 300, 250],
    "Entertainment": [100, 120, 80, 150],
    "Travelling": [50, 100, 60, 70],
    "Food": [250, 300, 280, 320],
}

# Creating a DataFrame
df = pd.DataFrame(data)

# Calculate total monthly expenses
df["Total"] = df[["Studies", "Entertainment", "Travelling", "Food"]].sum(axis=1)

# Display DataFrame
print("Monthly Expenses Data:")
print(df)

# 1. Plotting Bar Chart for Monthly Expenses
def plot_bar_chart(df):
    df.plot(
        x="Month",
        y=["Studies", "Entertainment", "Travelling", "Food"],
        kind="bar",
        figsize=(10, 6),
        stacked=True,
    )
    plt.title("Monthly Expenses by Category")
    plt.xlabel("Month")
    plt.ylabel("Expenses (in USD)")
    plt.legend(title="Categories")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()

# 2. Plotting Pie Charts for Each Month
def plot_pie_charts(df):
    for index, row in df.iterrows():
        categories = ["Studies", "Entertainment", "Travelling", "Food"]
        values = [row[cat] for cat in categories]
        
        plt.figure(figsize=(6, 6))
        plt.pie(
            values,
            labels=categories,
            autopct="%1.1f%%",
            startangle=140,
            colors=["#ff9999", "#66b3ff", "#99ff99", "#ffcc99"],
        )
        plt.title(f"Expense Distribution for {row['Month']}")
        plt.tight_layout()
        plt.show()

# 3. Visualizing Spending Trends
def plot_spending_trends(df):
    df.plot(
        x="Month",
        y=["Studies", "Entertainment", "Travelling", "Food", "Total"],
        kind="line",
        marker="o",
        figsize=(10, 6),
    )
    plt.title("Spending Trends Over Months")
    plt.xlabel("Month")
    plt.ylabel("Expenses (in USD)")
    plt.legend(title="Categories")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()

# Call the functions to visualize
plot_bar_chart(df)
plot_pie_charts(df)
plot_spending_trends(df)
