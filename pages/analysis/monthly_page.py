import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from data_manager import load_data

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Monthly Analysis", font=("Helvetica",18,"bold")).pack(pady=10)

    canvas_frame = tk.Frame(frame, width=800, height=400)
    canvas_frame.pack(padx=10, pady=5, fill="both", expand=False)

    fig, ax = plt.subplots(figsize=(8,4.5))
    canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
    canvas.get_tk_widget().pack(fill="both", expand=True)

    def refresh():
        ax.clear()
        
        current_df = load_data()
        
        if current_df.empty:
            canvas.draw()
            return

        current_df['Month'] = current_df['Date'].dt.to_period('M')
        monthly = current_df.groupby(['Month','Type'])['Amount'].sum().unstack(fill_value=0)
        monthly.plot(kind='bar', ax=ax)

        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        fig.subplots_adjust(bottom=0.25)

        ax.set_title("Monthly Income & Expenses")
        canvas.draw()

    refresh()
    return frame, refresh