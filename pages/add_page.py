import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from data_manager import safe_date_from_drops, save_data, load_categories
from data_manager import load_accounts, update_account_balance 
from datetime import datetime

APP_BG = "#e6f7ff"
LIGHT_GREEN_BTN = "#ccffcc" 

def create_add_page(frame, df, refresh_view_table_func, refresh_account_list_func, show_frame):
    frame.config(bg=APP_BG)
    for widget in frame.winfo_children():
        widget.destroy()

    tk.Label(frame, text="Add Transaction", font=("Helvetica", 18, "bold"), bg=APP_BG).pack(pady=8)
    
    all_categories = load_categories()

    date_frame = tk.Frame(frame, bg=APP_BG)
    date_frame.pack()
    cur_y = datetime.now().year
    years = [str(y) for y in range(cur_y - 3, cur_y + 6)]
    year_var = tk.StringVar(value=str(cur_y))
    ttk.Combobox(date_frame, textvariable=year_var, values=years, width=6).grid(row=0, column=1)
    months = [str(m).zfill(2) for m in range(1, 13)]
    month_var = tk.StringVar(value=datetime.now().strftime("%m"))
    ttk.Combobox(date_frame, textvariable=month_var, values=months, width=4).grid(row=0, column=2)
    days = [str(d).zfill(2) for d in range(1, 32)]
    day_var = tk.StringVar(value=datetime.now().strftime("%d"))
    ttk.Combobox(date_frame, textvariable=day_var, values=days, width=4).grid(row=0, column=3)

    tk.Label(frame, text="Account:", bg=APP_BG).pack(pady=(10, 0))
    account_var = tk.StringVar()
    current_accounts = [acc['name'] for acc in load_accounts()]
    ttk.Combobox(frame, textvariable=account_var, values=current_accounts).pack()
    if current_accounts:
        account_var.set(current_accounts[0])
    
    tk.Label(frame, text="Type (Income / Expense):", bg=APP_BG).pack(pady=(6, 0))
    type_var = tk.StringVar(value="Expense")
    type_combobox = ttk.Combobox(frame, textvariable=type_var, values=["Income", "Expense"])
    type_combobox.pack()

    tk.Label(frame, text="Category:", bg=APP_BG).pack(pady=(10, 0))
    cat_var = tk.StringVar()
    cat_combobox = ttk.Combobox(frame, textvariable=cat_var, values=all_categories["Expense"])
    cat_combobox.pack()
    if all_categories["Expense"]:
        cat_var.set(all_categories["Expense"][0])
        
    def update_categories(*args):
        selected_type = type_var.get()
        key = selected_type.title() 
        
        new_values = all_categories.get(key, [])
        
        cat_combobox['values'] = new_values
        
        if new_values:
            cat_var.set(new_values[0])
        else:
            cat_var.set("")

    type_var.trace_add("write", update_categories)
    
    update_categories()

    tk.Label(frame, text="Amount:", bg=APP_BG).pack(pady=(6, 0))
    amount_var = tk.StringVar()
    tk.Entry(frame, textvariable=amount_var).pack()

    tk.Label(frame, text="Notes (optional):", bg=APP_BG).pack(pady=(6, 0))
    notes_var = tk.StringVar()
    tk.Entry(frame, textvariable=notes_var, width=60).pack()

    def add_transaction_ui():
        date = safe_date_from_drops(year_var.get(), month_var.get(), day_var.get())
        if pd.isna(date):
            messagebox.showerror("Invalid Date", "Select a valid date.")
            return

        try:
            amt = float(amount_var.get())
            if amt <= 0:
                raise ValueError
        except Exception:
            messagebox.showerror("Invalid Amount", "Enter a positive number.")
            return

        typ = type_var.get().title()
        if typ not in ["Income", "Expense"]:
            messagebox.showerror("Invalid Type", "Type must be Income or Expense.")
            return
        
        account_name = account_var.get()
        if not account_name:
             messagebox.showerror("Invalid Account", "Select an account.")
             return

        cat = cat_var.get()
        if not cat:
            messagebox.showerror("Invalid Category", "Select a category.")
            return
            
        new_row = {
            'Date': pd.to_datetime(date).strftime("%Y-%m-%d"),
            'Category': cat,
            'Type': typ,
            'Amount': amt,
            'Notes': notes_var.get().strip()
        }

        balance_change = amt if typ == "Income" else -amt
        
        if not update_account_balance(account_name, balance_change):
            messagebox.showerror("Account Error", f"Failed to find and update account '{account_name}'. Check your Account Manager.")
            return
            
        df.loc[len(df)] = new_row
        save_data(df)

        refresh_view_table_func()
        
        refresh_account_list_func() 

        messagebox.showinfo("Added", f"Added {typ} {amt:.2f} to {account_name} on {date.date()}")

        amount_var.set("")
        notes_var.set("")

    tk.Button(frame, text="Add Transaction", command=add_transaction_ui, bg=LIGHT_GREEN_BTN, fg="black").pack(pady=10)
    tk.Button(frame, text="Back to Main Menu", command=lambda: show_frame("MainMenu"), bg="#FFFFFF").pack(pady=5)

    return frame