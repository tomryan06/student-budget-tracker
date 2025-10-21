import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
import pandas as pd
from data_manager import load_data, load_accounts, load_currency_symbol 
from tkinter import messagebox

FORECAST_COLOR = "#FF5722"
GRAPH_COLOR = "#03A9F4"

def create_frame(container, df):
    frame = tk.Frame(container)
    tk.Label(frame, text="Predict Future Balance", font=("Helvetica",18,"bold")).pack(pady=10)

    forecast_frame = tk.LabelFrame(frame, text="Runway Forecast", padx=10, pady=10)
    forecast_frame.pack(pady=5)
    
    tk.Label(forecast_frame, text="Total Net Worth (from Accounts):", font=("Helvetica", 11, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=2)
    total_balance_label = tk.Label(forecast_frame, text="N/A", font=("Helvetica", 12, "bold"), fg="#1B5E20")
    total_balance_label.grid(row=0, column=1, sticky="w", padx=5, pady=2)
    
    tk.Label(forecast_frame, text="Avg. Monthly Net Flow:").grid(row=1, column=0, sticky="w", padx=5, pady=2)
    net_flow_label = tk.Label(forecast_frame, text="N/A", font=("Helvetica", 11))
    net_flow_label.grid(row=1, column=1, sticky="w")
    
    tk.Label(forecast_frame, text="Runway (Months to Zero):").grid(row=2, column=0, sticky="w", padx=5, pady=2)
    runway_label = tk.Label(forecast_frame, text="N/A", font=("Helvetica", 14, "bold"), fg=FORECAST_COLOR)
    runway_label.grid(row=2, column=1, sticky="w")
    
    fig, ax = plt.subplots(figsize=(6,4))
    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.get_tk_widget().pack(pady=10)

    def calculate_forecast():
        currency_symbol = load_currency_symbol()
        
        accounts = load_accounts()
        current_balance = sum(float(acc.get('balance', 0.00)) for acc in accounts)
        total_balance_label.config(text=f"{currency_symbol} {current_balance:.2f}")

        current_df = load_data()
        
        if current_df.empty or len(current_df['Date'].unique()) < 2:
            net_flow_label.config(text=f"{currency_symbol} 0.00")
            runway_label.config(text="N/A (Insufficient Data)", fg=FORECAST_COLOR)
            return
        
        current_df['Date'] = pd.to_datetime(current_df['Date'], errors='coerce')
        current_df.dropna(subset=['Date'], inplace=True) 

        current_df['Signed_Amount'] = current_df.apply(
            lambda row: row['Amount'] if row['Type'] == 'Income' else -row['Amount'],
            axis=1
        )
        
        monthly_net_flow = current_df.set_index('Date').resample('ME')['Signed_Amount'].sum()
        
        avg_monthly_net_flow = monthly_net_flow.mean()
        
        runway_months = "Indefinite"
        runway_color = "#4CAF50"

        if avg_monthly_net_flow < 0:
            
            if current_balance <= 0:
                runway_months = "Negative Balance"
                runway_color = "red"
            else:
                runway = current_balance / abs(avg_monthly_net_flow)
                runway_months = f"{runway:.1f} Months"
                
                if runway < 1.0:
                    runway_color = "red"
                elif runway < 3.0:
                    runway_color = FORECAST_COLOR
                else:
                    runway_color = "#4CAF50"
        else:
            runway_months = "Positive Growth"


        net_flow_label.config(text=f"{currency_symbol} {avg_monthly_net_flow:.2f}")
        runway_label.config(text=runway_months, fg=runway_color)


    def refresh():
        ax.clear()
        
        current_df = load_data() 
        
        if current_df.empty: 
            ax.set_title("Cumulative Balance Trend (No Data)")
            canvas.draw()
            calculate_forecast()
            return
            
        current_df['Date'] = pd.to_datetime(current_df['Date'], errors='coerce')
        current_df.dropna(subset=['Date'], inplace=True) 

        current_df['Signed_Amount'] = current_df.apply(
            lambda row: row['Amount'] if row['Type'] == 'Income' else -row['Amount'],
            axis=1
        )

        daily_balance = current_df.sort_values('Date').groupby('Date')['Signed_Amount'].sum().cumsum()
        
        daily_balance.plot(kind='line', ax=ax, color=GRAPH_COLOR)
        
        ax.set_title("Cumulative Balance Trend")
        ax.set_xlabel("Date")
        ax.set_ylabel(f"Running Balance ({load_currency_symbol()})") 
        ax.grid(True, linestyle='--', alpha=0.6)
        
        calculate_forecast() 

        canvas.draw()

    refresh()
    
    return frame, refresh