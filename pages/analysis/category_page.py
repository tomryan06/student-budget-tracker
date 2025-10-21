import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd
from data_manager import load_data 

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Category Analysis (Income & Expense)", font=("Helvetica",18,"bold")).pack(pady=10)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8, 4))
    
    fig.tight_layout(pad=3.0) 
    
    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def refresh():
        ax1.clear()
        ax2.clear()
        
        current_df = load_data()
        
        if current_df.empty: 
            ax1.set_title("Expense by Category (No Data)")
            ax2.set_title("Income by Category (No Data)")
            canvas.draw()
            return
            
        cat_exp = current_df[current_df['Type']=="Expense"].groupby("Category")["Amount"].sum()
        if not cat_exp.empty:
            cat_exp.plot(kind='pie', ax=ax1, autopct='%1.1f%%', startangle=90)
            ax1.set_ylabel('')
            ax1.set_title("Expense by Category")
        else:
            ax1.set_title("Expense by Category (No Expenses Found)")
            ax1.axis('off')

        cat_income = current_df[current_df['Type']=="Income"].groupby("Category")["Amount"].sum()
        if not cat_income.empty:
            cat_income.plot(kind='pie', ax=ax2, autopct='%1.1f%%', startangle=90)
            ax2.set_ylabel('')
            ax2.set_title("Income by Category")
        else:
            ax2.set_title("Income by Category (No Income Found)")
            ax2.axis('off')
            
        canvas.draw()

    refresh()
    return frame, refresh