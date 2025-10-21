import tkinter as tk
from tkinter import messagebox, ttk
from data_manager import load_categories, save_categories, save_data, DEFAULT_CATEGORIES
from data_manager import load_currency_symbol, save_currency_symbol, AVAILABLE_CURRENCIES

APP_BG = "#e6f7ff"

def create_settings_page(frame, df, show_frame, refresh_view_table_func):
    frame.config(bg=APP_BG)
    for widget in frame.winfo_children():
        widget.destroy()

    tk.Label(frame, text="Settings", font=("Helvetica", 18, "bold"), bg=APP_BG).pack(pady=10)

    tk.Button(frame, text="Manage Accounts", 
              command=lambda: show_frame("AccountManagerPage"), 
              width=30, height=2, bg="#FFFFFF").pack(pady=10)
              
    tk.Label(frame, text="Currency Settings", font=("Helvetica", 14), bg=APP_BG).pack(pady=(15, 5)) 
    
    currency_frame = tk.Frame(frame, bg=APP_BG)
    currency_frame.pack(pady=5)
    
    tk.Label(currency_frame, text="Select Currency Symbol:", bg=APP_BG).grid(row=0, column=0, padx=5)
    
    currency_var = tk.StringVar(value=load_currency_symbol())
    currency_options = list(AVAILABLE_CURRENCIES.keys())

    def update_currency():
        new_symbol = currency_var.get()
        save_currency_symbol(new_symbol)
        messagebox.showinfo("Currency Updated", f"Currency symbol set to {new_symbol}.")
        refresh_view_table_func()

    ttk.Combobox(currency_frame, textvariable=currency_var, values=currency_options, width=10, state="readonly").grid(row=0, column=1, padx=5)
    tk.Button(currency_frame, text="Apply", command=update_currency, bg="#ccffcc").grid(row=0, column=2, padx=5)

    tk.Label(frame, text="Edit Categories", font=("Helvetica", 14), bg=APP_BG).pack(pady=(15, 5))
    
    cat_type_frame = tk.Frame(frame, bg=APP_BG)
    cat_type_frame.pack(pady=2)
    cat_type_var = tk.StringVar(value="Expense")
    ttk.Combobox(cat_type_frame, textvariable=cat_type_var, values=["Expense", "Income"], width=10, state="readonly").pack(side=tk.LEFT)
    tk.Label(cat_type_frame, text=" Categories:", bg=APP_BG).pack(side=tk.LEFT)
    

    category_listbox = tk.Listbox(frame, height=8, width=30)
    category_listbox.pack(pady=5)

    cat_entry_var = tk.StringVar()
    tk.Entry(frame, textvariable=cat_entry_var, width=25).pack(pady=2)

    def refresh_categories(*args):
        current_type = cat_type_var.get()
        categories = load_categories()
        
        category_listbox.delete(0, tk.END)
        current_list = categories.get(current_type, [])
        
        for cat in current_list:
            category_listbox.insert(tk.END, cat)
            
        return categories, current_list

    cat_type_var.trace_add("write", refresh_categories)
    

    def add_category():
        new_cat = cat_entry_var.get().strip()
        if not new_cat:
            return
            
        current_type = cat_type_var.get()
        categories = load_categories()
        current_list = categories.get(current_type, [])
        
        if new_cat in current_list:
            messagebox.showwarning("Exists", f"Category '{new_cat}' already exists in {current_type} list.")
            return
            
        current_list.append(new_cat)
        categories[current_type] = current_list
        save_categories(categories)
        refresh_categories()
        cat_entry_var.set("")

    def delete_category():
        sel = category_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        
        current_type = cat_type_var.get()
        categories = load_categories()
        current_list = categories.get(current_type, [])
        
        if idx >= len(current_list): return
        
        cat = current_list[idx]
        if not messagebox.askyesno("Confirm Delete", f"Delete category '{cat}' from {current_type} list?"):
            return

        current_list.pop(idx)
        categories[current_type] = current_list
        save_categories(categories)
        refresh_categories()

    def rename_category():
        sel = category_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        
        current_type = cat_type_var.get()
        categories = load_categories()
        current_list = categories.get(current_type, [])
        
        if idx >= len(current_list): return
        
        old_name = current_list[idx]
        new_name = cat_entry_var.get().strip()
        
        if not new_name:
            return
            
        if new_name in current_list:
            messagebox.showwarning("Exists", f"Category '{new_name}' already exists in {current_type} list.")
            return

        current_list[idx] = new_name
        categories[current_type] = current_list
        save_categories(categories)

        df.loc[df['Category'] == old_name, 'Category'] = new_name
        save_data(df)

        refresh_view_table_func()
        refresh_categories()
        cat_entry_var.set("")
        messagebox.showinfo("Renamed", f"Category '{old_name}' renamed to '{new_name}' in all transactions and settings.")

    def reset_categories():
        if not messagebox.askyesno("Reset Categories", "Reset ALL categories (Income and Expense) to default?"):
            return
        
        save_categories(DEFAULT_CATEGORIES)
        
        refresh_categories() 
        
        messagebox.showinfo("Reset", "All categories have been reset to default.")

    btn_frame = tk.Frame(frame, bg=APP_BG)
    btn_frame.pack(pady=5)
    
    tk.Button(btn_frame, text="Add", command=add_category, width=10, bg="#FFFFFF").grid(row=0, column=0, padx=3)
    tk.Button(btn_frame, text="Rename", command=rename_category, width=10, bg="#FFFFFF").grid(row=0, column=1, padx=3)
    tk.Button(btn_frame, text="Delete", command=delete_category, width=10, bg="#FFFFFF").grid(row=0, column=2, padx=3)
    tk.Button(frame, text="Reset to Default Categories", command=reset_categories, width=25, bg="#ffcccc").pack(pady=10)
    tk.Button(frame, text="Back to Main Menu", command=lambda: show_frame("MainMenu"), bg="#FFFFFF").pack(pady=10)

    refresh_categories()