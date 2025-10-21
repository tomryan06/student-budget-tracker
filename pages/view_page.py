import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from data_manager import save_data, load_categories, load_data, load_currency_symbol 

APP_BG = "#e6f7ff"

def create_view_page(frame, df, show_frame):
    frame.config(bg=APP_BG)
    for widget in frame.winfo_children():
        widget.destroy()

    tk.Label(frame, text="View & Edit Transactions", font=("Helvetica", 16, "bold"), bg=APP_BG).pack(pady=8)

    cols = ("Date", "Category", "Type", "Amount", "Notes")
    table = ttk.Treeview(frame, columns=cols, show="headings", selectmode="browse", height=15)
    
    table.column("Date", width=100, anchor=tk.CENTER)
    table.column("Category", width=150, anchor=tk.W)
    table.column("Type", width=80, anchor=tk.CENTER)
    table.column("Amount", width=100, anchor=tk.E)
    table.column("Notes", width=350, anchor=tk.W)
    
    for c in cols:
        table.heading(c, text=c)
        
    table.pack(padx=10, pady=8, fill="x")

    def refresh_table():
        current_df = load_data() 
        currency_symbol = load_currency_symbol()
        
        if not current_df.empty and 'Date' in current_df.columns:
            current_df['Date'] = pd.to_datetime(current_df['Date'], errors='coerce')
            current_df.sort_values(by='Date', ascending=False, inplace=True) 

        for it in table.get_children():
            table.delete(it)

        if current_df.empty:
            return

        for i, r in current_df.reset_index(drop=True).iterrows():
            date_val = r['Date']
            try:
                date_str = pd.to_datetime(date_val).strftime("%Y-%m-%d") if pd.notna(date_val) else ""
            except Exception:
                date_str = str(date_val)
            
            notes_val = "" if pd.isna(r.get('Notes')) else str(r.get('Notes'))
            
            amount_str = f"{currency_symbol}{r['Amount']:.2f}"
            
            table.insert("", "end", iid=str(i),
                         values=(date_str, r['Category'], r['Type'], amount_str, notes_val))

    refresh_table()

    def edit_selected():
        sel = table.selection()
        if not sel:
            return messagebox.showwarning("Select Row", "Choose a row to edit.")
        
        current_df = load_data() 
        idx = int(sel[0]) 
        
        if idx not in current_df.index:
            messagebox.showerror("Error", "Transaction index error. Please try again.")
            return

        record = current_df.loc[idx].copy()
        currency_symbol = load_currency_symbol()
        all_categories = load_categories()
        
        # Determine category list based on current type
        initial_type = record.get('Type', 'Expense')
        cat_list = all_categories.get(initial_type, [])


        ew = tk.Toplevel(frame)
        ew.title("Edit Transaction")
        ew.geometry("400x350")
        tk.Label(ew, text="Edit Transaction", font=("Helvetica", 14, "bold")).pack(pady=6)

        date_str = pd.to_datetime(record['Date']).strftime("%Y-%m-%d") if pd.notna(record['Date']) else ""
        ed_date_var = tk.StringVar(value=date_str)
        tk.Label(ew, text="Date (YYYY-MM-DD)").pack()
        tk.Entry(ew, textvariable=ed_date_var).pack()
        
        ed_cat_var = tk.StringVar(value=record['Category'])
        ed_type_var = tk.StringVar(value=initial_type)
        
        def update_edit_categories(*args):
            selected_type = ed_type_var.get().title()
            new_list = all_categories.get(selected_type, [])
            cat_combo.config(values=new_list)
            if ed_cat_var.get() not in new_list:
                ed_cat_var.set(new_list[0] if new_list else "")

        tk.Label(ew, text="Type").pack()
        type_combo = ttk.Combobox(ew, values=["Income", "Expense"], textvariable=ed_type_var)
        type_combo.pack()
        type_combo.bind("<<ComboboxSelected>>", update_edit_categories)
        
        tk.Label(ew, text="Category").pack()
        cat_combo = ttk.Combobox(ew, values=cat_list, textvariable=ed_cat_var)
        cat_combo.pack()
        
        ed_amt_var = tk.StringVar(value=f"{record['Amount']:.2f}")
        tk.Label(ew, text=f"Amount ({currency_symbol})").pack()
        tk.Entry(ew, textvariable=ed_amt_var).pack()
        
        notes_content = '' if pd.isna(record.get('Notes')) else str(record.get('Notes'))
        ed_notes_var = tk.StringVar(value=notes_content)
        tk.Label(ew, text="Notes").pack()
        tk.Entry(ew, textvariable=ed_notes_var, width=40).pack()
        
        update_edit_categories()


        def save_ed():
            try:
                new_date = pd.to_datetime(ed_date_var.get(), errors='coerce')
                if pd.isna(new_date):
                    raise ValueError("Invalid date format.")
                new_amt = float(ed_amt_var.get())
                if new_amt <= 0:
                    raise ValueError("Amount must be positive.")
            except Exception as e:
                messagebox.showerror("Invalid Input", f"Check inputs: {e}")
                return

            current_df.loc[idx, 'Date'] = new_date.strftime("%Y-%m-%d")
            current_df.loc[idx, 'Category'] = ed_cat_var.get()
            current_df.loc[idx, 'Type'] = ed_type_var.get()
            current_df.loc[idx, 'Amount'] = new_amt
            current_df.loc[idx, 'Notes'] = ed_notes_var.get().strip()
            
            save_data(current_df) 
            
            refresh_table() 
            ew.destroy()
            messagebox.showinfo("Saved", "Transaction updated successfully.")

        tk.Button(ew, text="Save", command=save_ed).pack(pady=8)

    def delete_selected():
        sel = table.selection()
        if not sel:
            return messagebox.showwarning("Select Row", "Choose a row to delete.")
        
        current_df = load_data()
        idx = int(sel[0])

        if idx not in current_df.index:
            messagebox.showerror("Error", "Transaction index error. Please try again.")
            return

        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this transaction?"):
            return

        current_df.drop(index=idx, inplace=True)
        save_data(current_df) 
        
        refresh_table() 
        messagebox.showinfo("Deleted", "Transaction deleted successfully.")

    btn_frame = tk.Frame(frame, bg=APP_BG)
    btn_frame.pack(pady=8)
    
    tk.Button(btn_frame, text="Edit Selected", command=edit_selected, width=20, bg="#FFFFFF").grid(row=0, column=0, padx=6)
    tk.Button(btn_frame, text="Delete Selected", command=delete_selected, width=20, bg="#FFFFFF").grid(row=0, column=1, padx=6)
    tk.Button(btn_frame, text="Back to Main Menu", command=lambda: show_frame("MainMenu"), width=20, bg="#FFFFFF").grid(row=0, column=2, padx=6)

    frame.refresh_func = refresh_table 
    return frame, refresh_table