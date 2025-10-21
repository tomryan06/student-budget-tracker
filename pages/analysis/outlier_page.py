import tkinter as tk
from tkinter import ttk
import pandas as pd
from data_manager import load_data

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Outlier Transactions", font=("Helvetica",18,"bold")).pack(pady=10)

    table = ttk.Treeview(frame, columns=["Date","Category","Type","Amount","Notes"], show="headings")
    for c in ["Date","Category","Type","Amount","Notes"]: table.heading(c,text=c)
    table.pack(pady=10, fill="x")

    def refresh():
        for it in table.get_children(): table.delete(it)
        
        current_df = load_data()
        
        if current_df.empty: return
        
        q_low = current_df["Amount"].quantile(0.05)
        q_high = current_df["Amount"].quantile(0.95)
        outliers = current_df[(current_df["Amount"]<q_low) | (current_df["Amount"]>q_high)]
        
        for i,r in outliers.iterrows():
            date_str = r["Date"].strftime("%Y-%m-%d") if pd.notna(r["Date"]) else ""
            
            notes_val = "" if pd.isna(r.get("Notes")) else str(r.get("Notes"))
            
            table.insert("", "end", values=(date_str, r["Category"], r["Type"], f"{r['Amount']:.2f}", notes_val))

    refresh()
    return frame, refresh