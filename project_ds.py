import pandas as pd
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import matplotlib.pyplot as plt
from tkinter import Tk, Label, Entry, Button, OptionMenu, StringVar, Toplevel, Frame
from tkinter import ttk
from tkcalendar import Calendar

# Initialize the DataFrame to store expenses
data = {
    "Date": [],
    "Category": [],
    "Amount": [],
    "Remaining Balance": []
}
df = pd.DataFrame(data)

categories = ["Studies", "Entertainment", "Travelling", "Food", "Others"]
monthly_pocket_money = 0
remaining_balance = 0

# Function to set monthly pocket money
def set_pocket_money():
    global monthly_pocket_money, remaining_balance
    try:
        monthly_pocket_money = int(pocket_money_entry.get())
        remaining_balance = monthly_pocket_money
        result_label.config(text=f"Monthly Pocket Money set to ${monthly_pocket_money}.", fg="green")
        pocket_money_entry.delete(0, "end")
        update_table()
    except ValueError:
        result_label.config(text="Please enter a valid amount!", fg="red")

# Function to show the calendar
def show_calendar():
    def select_date():
        selected_date.set(cal.get_date())
        calendar_window.destroy()
    
    calendar_window = Toplevel(root)
    calendar_window.title("Select Date")
    cal = Calendar(calendar_window, date_pattern="yyyy-mm-dd")
    cal.pack(pady=10)
    Button(calendar_window, text="Select", command=select_date).pack(pady=10)

# Function to add an expense and plot the graph
def add_expense():
    global df, remaining_balance
    date = selected_date.get()
    category = category_var.get()
    amount = amount_entry.get()
    
    # Validate input
    if not amount.isdigit():
        result_label.config(text="Please enter a valid amount!", fg="red")
        return
    if date == "":
        result_label.config(text="Please select a date first!", fg="red")
        return

    amount = int(amount)
    
    # Check remaining balance
    if amount > remaining_balance:
        result_label.config(text="Insufficient balance!", fg="red")
        return

    # Deduct from remaining balance
    remaining_balance -= amount
    
    # Append data to the DataFrame
    new_row = {"Date": date, "Category": category, "Amount": amount, "Remaining Balance": remaining_balance}
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    
    # Update result message
    result_label.config(
        text=f"Added ${amount} to {category} on {date}. Remaining balance: ${remaining_balance}.", 
        fg="green"
    )
    amount_entry.delete(0, "end")
    
    # Update the table
    update_table()
    
    # Plot daily expenses graph
    plot_daily_expenses()

# Function to plot daily expenses
def plot_daily_expenses():
    if df.empty:
        return
    
    # Convert the "Date" column to datetime and group by date to sum the expenses
    df['Date'] = pd.to_datetime(df['Date'])
    daily_expenses = df.groupby("Date")["Amount"].sum()

    # Plotting the graph
    daily_expenses.plot(kind="bar", figsize=(10, 6), color='skyblue')
    plt.title("Daily Expenses")
    plt.xlabel("Date")
    plt.ylabel("Amount (in USD)")
    plt.xticks(rotation=45)
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()

# Function to calculate total expenses for a specific month
def calculate_monthly_expenses():
    global df
    month = month_var.get()
    if df.empty:
        result_label.config(text="No expenses recorded yet.", fg="blue")
        return
    
    # Extract the month from the "Date" column and calculate total
    df["Month"] = pd.to_datetime(df["Date"]).dt.strftime("%B")
    monthly_total = df[df["Month"] == month]["Amount"].sum()
    result_label.config(text=f"Total expenses for {month}: ${monthly_total}", fg="blue")

# Function to plot charts
def plot_charts():
    if df.empty:
        result_label.config(text="No expenses recorded yet.", fg="blue")
        return
    
    df["Month"] = pd.to_datetime(df["Date"]).dt.strftime("%B")
    monthly_expenses = df.groupby(["Month", "Category"])["Amount"].sum().unstack(fill_value=0)
    total_expenses = df.groupby("Month")["Amount"].sum()

    # Bar Chart
    monthly_expenses.plot(kind="bar", stacked=True, figsize=(10, 6))
    plt.title("Monthly Expenses by Category")
    plt.xlabel("Month")
    plt.ylabel("Expenses (in USD)")
    plt.legend(title="Categories")
    plt.grid(axis="y", linestyle="--", alpha=0.7)
    plt.tight_layout()
    plt.show()

    # Pie Chart for the latest month
    latest_month = df["Month"].iloc[-1]
    latest_data = monthly_expenses.loc[latest_month]
    latest_data.plot.pie(
        figsize=(6, 6),
        autopct="%1.1f%%",
        startangle=140,
        colors=["#ff9999", "#66b3ff", "#99ff99", "#ffcc99", "#c2c2f0"]
    )
    plt.title(f"Expense Distribution for {latest_month}")
    plt.ylabel("")  # Remove y-label
    plt.tight_layout()
    plt.show()

# Function to update the table
def update_table():
    for row in table.get_children():
        table.delete(row)
    for _, row in df.iterrows():
        table.insert("", "end", values=list(row))

# Function to send email with spending details
def send_email():
    if df.empty:
        result_label.config(text="No expenses recorded yet.", fg="blue")
        return
    
    # Get the dad's email from the entry field
    dad_email = dad_email_entry.get()
    if dad_email == "":
        result_label.config(text="Please enter your dad's email!", fg="red")
        return
    
    # Extract current month's expenses
    current_month = pd.to_datetime(df["Date"]).dt.strftime("%B").iloc[-1]
    monthly_expenses = df[df["Month"] == current_month]
    total_spent = monthly_expenses["Amount"].sum()
    categories_spent = monthly_expenses.groupby("Category")["Amount"].sum().to_dict()
    
    # Prepare the email content
    subject = f"Monthly Spending Summary for {current_month}"
    body = f"Dear Dad,\n\nHere is the spending summary for {current_month}:\n\n"
    body += f"Total Spent: ${total_spent}\n\n"
    body += "Breakdown by Category:\n"
    for category, amount in categories_spent.items():
        body += f"{category}: ${amount}\n"
    body += f"\nRemaining Balance: ${remaining_balance}\n\nBest regards,\nYour Student"
    
    # Send the email
    try:
        msg = MIMEMultipart()
        msg['From'] = "yaswanthnelluri6@gmail.com"  # Your email
        msg['To'] = dad_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        
        # SMTP server details (change to your email provider's details)
        server = smtplib.SMTP('smtp.gmail.com', 587)  # Gmail SMTP server
        server.starttls()
        server.login("yaswanthnelluri6@gmail.com", "qejs dhga wtvt djae ")  # Your email login credentials
        server.sendmail("yaswanthnelluri6@gmail.com", dad_email, msg.as_string())  # Send email
        server.quit()
        
        result_label.config(text="Email sent successfully!", fg="green")
    except Exception as e:
        result_label.config(text=f"Failed to send email: {str(e)}", fg="red")

# Tkinter GUI for input
root = Tk()
root.title("Student Budget Finance Tracker")

# Monthly Pocket Money Entry
Label(root, text="Enter Monthly Pocket Money:", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10)
pocket_money_entry = Entry(root)
pocket_money_entry.grid(row=0, column=1, padx=10, pady=10)
Button(root, text="Set Pocket Money", command=set_pocket_money).grid(row=0, column=2, padx=10, pady=10)

# Date Selection
Label(root, text="Select Date:", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10)
selected_date = StringVar()
Button(root, text="Choose Date", command=show_calendar).grid(row=1, column=1, padx=10, pady=10)

# Category dropdown
Label(root, text="Select Category:", font=("Arial", 12)).grid(row=2, column=0, padx=10, pady=10)
category_var = StringVar(value=categories[0])
category_menu = OptionMenu(root, category_var, *categories)
category_menu.grid(row=2, column=1, padx=10, pady=10)

# Amount entry
Label(root, text="Enter Amount:", font=("Arial", 12)).grid(row=3, column=0, padx=10, pady=10)
amount_entry = Entry(root)
amount_entry.grid(row=3, column=1, padx=10, pady=10)

# Add Expense Button
Button(root, text="Add Expense", command=add_expense).grid(row=3, column=2, padx=10, pady=10)

# Result Label
result_label = Label(root, text="", font=("Arial", 12))
result_label.grid(row=4, column=0, columnspan=3, padx=10, pady=10)

# Expenses Table
table = ttk.Treeview(root, columns=("Date", "Category", "Amount", "Remaining Balance"), show="headings")
table.heading("Date", text="Date")
table.heading("Category", text="Category")
table.heading("Amount", text="Amount")
table.heading("Remaining Balance", text="Remaining Balance")
table.grid(row=5, column=0, columnspan=3, padx=10, pady=10)

# Month dropdown for monthly calculation
Label(root, text="Select Month:", font=("Arial", 12)).grid(row=6, column=0, padx=10, pady=10)
month_var = StringVar(value="January")
month_menu = OptionMenu(root, month_var, *["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"])
month_menu.grid(row=6, column=1, padx=10, pady=10)

Button(root, text="Calculate Monthly Expenses", command=calculate_monthly_expenses).grid(row=6, column=2, padx=10, pady=10)

# Plot charts Button
Button(root, text="Plot Charts", command=plot_charts).grid(row=7, column=0, columnspan=3, padx=10, pady=10)

# Dad's email entry for sending email
Label(root, text="Enter Dad's Email:", font=("Arial", 12)).grid(row=8, column=0, padx=10, pady=10)
dad_email_entry = Entry(root)
dad_email_entry.grid(row=8, column=1, padx=10, pady=10)

Button(root, text="Send Spending Email", command=send_email).grid(row=8, column=2, padx=10, pady=10)

root.mainloop()
