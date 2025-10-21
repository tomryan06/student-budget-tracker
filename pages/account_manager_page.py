import tkinter as tk
from tkinter import messagebox, ttk
from data_manager import load_accounts, save_accounts, load_currency_symbol

def create_account_manager_page(frame, show_frame):
    
    APP_BG = "#e6f7ff" 
    
    frame.config(bg=APP_BG) 
    for widget in frame.winfo_children():
        widget.destroy()

    tk.Label(frame, text="Account Manager", font=("Helvetica", 18, "bold"), bg=APP_BG).pack(pady=10)

    cols = ("Name", "Balance")
    account_table = ttk.Treeview(frame, columns=cols, show="headings", height=10)
    
    account_table.column("Name", width=200, anchor=tk.W)
    account_table.column("Balance", width=150, anchor=tk.E)
    
    account_table.heading("Name", text="Account Name")
    account_table.heading("Balance", text="Current Balance")
        
    account_table.pack(padx=10, pady=5)

    input_frame = tk.LabelFrame(frame, text="Add/Update Account", padx=10, pady=10)
    input_frame.pack(pady=10)

    tk.Label(input_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    name_var = tk.StringVar()
    tk.Entry(input_frame, textvariable=name_var, width=25).grid(row=0, column=1, padx=5, pady=5)

    tk.Label(input_frame, text="Initial/New Balance:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
    balance_var = tk.StringVar()
    tk.Entry(input_frame, textvariable=balance_var, width=25).grid(row=1, column=1, padx=5, pady=5)
    
    def refresh_accounts_list():
        accounts = load_accounts()
        currency_symbol = load_currency_symbol() 
        
        for it in account_table.get_children():
            account_table.delete(it)
            
        for i, acc in enumerate(accounts):
            balance_float = float(acc.get('balance', 0.00))
            
            account_table.insert("", "end", iid=str(i),
                         values=(acc['name'], f"{currency_symbol}{balance_float:.2f}"))
        return accounts

    def add_or_update_account():
        name = name_var.get().strip()
        balance_str = balance_var.get().strip()
        
        if not name:
            messagebox.showwarning("Input Error", "Account name cannot be empty.")
            return

        try:
            balance = float(balance_str)
        except ValueError:
            messagebox.showwarning("Input Error", "Please enter a valid number for the balance.")
            return

        accounts = load_accounts()
        found = False
        for acc in accounts:
            if acc['name'] == name:
                acc['balance'] = round(balance, 2)
                found = True
                break
        
        if not found:
            accounts.append({"name": name, "balance": round(balance, 2)})
            
        save_accounts(accounts)
        refresh_accounts_list()
        name_var.set("")
        balance_var.set("")
        messagebox.showinfo("Success", f"Account '{name}' updated or added.")

    def delete_account():
        sel = account_table.selection()
        if not sel:
            messagebox.showwarning("Selection Error", "Select an account to delete.")
            return
        
        idx = int(sel[0]) 
        accounts = load_accounts()
        
        if idx >= len(accounts):
            messagebox.showerror("Error", "Invalid account selection.")
            return
            
        account_name = accounts[idx]['name']

        if not messagebox.askyesno("Confirm Delete", f"Permanently delete account '{account_name}' and its balance?"):
            return

        accounts.pop(idx)
        save_accounts(accounts)
        refresh_accounts_list()
        messagebox.showinfo("Deleted", f"Account '{account_name}' removed.")

    btn_frame = tk.Frame(frame, bg=APP_BG)
    btn_frame.pack(pady=10)
    
    tk.Button(input_frame, text="Add / Update Account", command=add_or_update_account, width=20, bg="#ccffcc").grid(row=2, column=0, columnspan=2, pady=10)
    
    tk.Button(btn_frame, text="Delete Selected Account", command=delete_account, width=20, bg="#ffcccc").pack(side=tk.LEFT, padx=10)
    
    tk.Button(btn_frame, text="Back to Settings", command=lambda: show_frame("SettingsPage"), width=20, bg="#FFFFFF").pack(side=tk.LEFT, padx=10)

    refresh_accounts_list()
    
    return frame, refresh_accounts_list