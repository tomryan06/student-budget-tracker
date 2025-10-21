import tkinter as tk
from tkinter import messagebox, filedialog
import pandas as pd
from data_manager import save_data, load_data, CSV_FILE

APP_BG = "#e6f7ff"

def create_import_export_page(frame, df, show_frame, refresh_view_table_func):
    frame.config(bg=APP_BG)
    for widget in frame.winfo_children():
        widget.destroy()

    tk.Label(frame, text="Data Import / Export", font=("Helvetica", 18, "bold"), bg=APP_BG).pack(pady=10)
    
    def export_data():
        if df.empty:
            messagebox.showwarning("Export Failed", "The transaction data is currently empty.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile="budget_data_export.csv",
            title="Save Transaction Data"
        )
        
        if file_path:
            try:
                df.to_csv(file_path, index=False)
                messagebox.showinfo("Export Success", f"Data successfully exported to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export data: {e}")

    def import_data():
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv")],
            title="Select CSV File to Import"
        )
        
        if file_path:
            if file_path.endswith(CSV_FILE):
                messagebox.showwarning("Warning", "Cannot import the currently active data file.")
                return

            if not messagebox.askyesno("Confirm Import", 
                                       "Are you sure you want to merge this file with your existing data?\nThis action cannot be undone."):
                return
            
            try:
                imported_df = pd.read_csv(file_path)

                expected_cols = ['Date', 'Category', 'Type', 'Amount', 'Notes']
                col_map = {col.lower(): col for col in expected_cols}
                
                new_columns = {}
                for col in imported_df.columns:
                    if col.lower() in col_map:
                        new_columns[col] = col_map[col.lower()]
                
                if not all(col in new_columns.values() for col in expected_cols):
                     missing_cols = set(expected_cols) - set(new_columns.values())
                     messagebox.showerror("Import Error", f"Import file is missing required columns: {', '.join(missing_cols)}.")
                     return

                imported_df.rename(columns=new_columns, inplace=True)
                imported_df = imported_df[expected_cols]

                current_df = load_data() 
                
                merged_df = pd.concat([current_df, imported_df], ignore_index=True)
                save_data(merged_df)

                refresh_view_table_func() 
                show_frame("ViewPage") 
                
                messagebox.showinfo("Import Success", f"Successfully imported and merged {len(imported_df)} records.")
                
            except Exception as e:
                messagebox.showerror("Import Error", f"An error occurred during import. Check file format/content:\n{e}")

    export_frame = tk.LabelFrame(frame, text="Export Current Data", padx=10, pady=10)
    export_frame.pack(pady=15, padx=50, fill="x")
    tk.Label(export_frame, text="Save a copy of your current transactions to a CSV file (recommended backup).").pack(pady=5)
    tk.Button(export_frame, text="Export Data to CSV", command=export_data, width=30, height=2, bg="#FFFFFF").pack(pady=10)

    import_frame = tk.LabelFrame(frame, text="Import External Data", padx=10, pady=10)
    import_frame.pack(pady=15, padx=50, fill="x")
    tk.Label(import_frame, text="Merge data from a CSV file. File must have 'Date', 'Category', 'Type', 'Amount', 'Notes' columns.").pack(pady=5)
    tk.Button(import_frame, text="Import & Merge CSV", command=import_data, width=30, height=2, bg="#FFFFFF").pack(pady=10)

    tk.Button(frame, text="Back to Main Menu", command=lambda: show_frame("MainMenu"), width=30, bg="#FFFFFF").pack(pady=20)