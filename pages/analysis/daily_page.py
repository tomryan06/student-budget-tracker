import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd # <-- FIX: Missing pandas import
from data_manager import load_data

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Daily Analysis", font=("Helvetica",18,"bold")).pack(pady=10)

    fig, ax = plt.subplots(figsize=(8, 5))
    
    canvas = FigureCanvasTkAgg(fig, master=frame)
    
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def refresh():
        ax.clear()
        
        current_df = load_data()
        
        if current_df.empty: 
            canvas.draw()
            return
            
        # This line now works because pd is imported
        current_df['Date'] = pd.to_datetime(current_df['Date'], errors='coerce')
        daily = current_df.groupby('Date')['Amount'].sum()
        daily.plot(kind='line', ax=ax)
        ax.set_title("Daily Total Transactions")
        
        ax.grid(True, linestyle='--', alpha=0.6)
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        fig.tight_layout()
        
        canvas.draw()

    refresh()
    return frame, refresh