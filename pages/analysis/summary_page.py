import tkinter as tk
from tkinter import ttk
import pandas as pd
from data_manager import load_data

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Summary Report", font=("Helvetica",18,"bold")).pack(pady=10)

    cols = ["Metric", "Value"]
    table = ttk.Treeview(frame, columns=cols, show="headings", height=5)
    for c in cols: table.heading(c,text=c); table.column(c,width=200)
    table.pack(pady=10)

    def refresh():
        for it in table.get_children(): table.delete(it)
        
        current_df = load_data()
        
        if current_df.empty: 
            return
            
        total_income = current_df[current_df["Type"]=="Income"]["Amount"].sum()
        total_expense = current_df[current_df["Type"]=="Expense"]["Amount"].sum()
        net_balance = total_income - total_expense
        rows = [("Total Income", f"{total_income:.2f}"),
                ("Total Expenses", f"{total_expense:.2f}"),
                ("Net Balance", f"{net_balance:.2f}")]
        for r in rows: table.insert("", "end", values=r)

    refresh()
    return frame, refresh