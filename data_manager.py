import os
import json
import pandas as pd
import numpy as np
from appdirs import user_data_dir

APP_NAME = "StudentBudgetTracker"
DATA_DIR = user_data_dir(APP_NAME, "StudentBudgetTracker")

if not os.path.exists(DATA_DIR):
    os.makedirs(DATA_DIR)

CSV_FILE = os.path.join(DATA_DIR, "budget_data.csv")
CATEGORY_FILE = os.path.join(DATA_DIR, "categories.json")
ACCOUNT_FILE = os.path.join(DATA_DIR, "accounts.json")
CURRENCY_FILE = os.path.join(DATA_DIR, "currency.json")

DEFAULT_CATEGORIES = {
    "Expense": ["Food", "Rent", "Transport", "Books", "Entertainment", "Other"],
    "Income": ["Salary", "Scholarship", "Loan", "Gift", "Other"] 
}
DEFAULT_ACCOUNTS = [{"name": "Checking", "balance": 0.00}]

AVAILABLE_CURRENCIES = {
    "$": "USD (US Dollar)",
    "£": "GBP (British Pound)",
    "€": "EUR (Euro)",
    "¥": "JPY (Japanese Yen)",
    "A$": "AUD (Australian Dollar)",
    "C$": "CAD (Canadian Dollar)",
}

def load_currency_symbol():
    DEFAULT_SYMBOL = "£" 
    
    if not os.path.exists(CURRENCY_FILE):
        return DEFAULT_SYMBOL
    try:
        with open(CURRENCY_FILE, "r") as f:
            data = json.load(f)
        symbol = data.get('symbol', DEFAULT_SYMBOL)
        return symbol if symbol in AVAILABLE_CURRENCIES else DEFAULT_SYMBOL
    except Exception:
        return DEFAULT_SYMBOL

def save_currency_symbol(symbol):
    if symbol in AVAILABLE_CURRENCIES:
        data = {'symbol': symbol}
        with open(CURRENCY_FILE, "w") as f:
            json.dump(data, f, indent=2)

def load_categories():
    if not os.path.exists(CATEGORY_FILE):
        with open(CATEGORY_FILE, "w") as f:
            json.dump(DEFAULT_CATEGORIES, f, indent=2)
            
    try:
        with open(CATEGORY_FILE, "r") as f:
            cats = json.load(f)
            
        if not isinstance(cats, dict) or "Expense" not in cats or "Income" not in cats:
            cats = DEFAULT_CATEGORIES
            
        cats["Expense"].sort()
        cats["Income"].sort()
            
    except Exception:
        cats = DEFAULT_CATEGORIES
        
    return cats

def save_categories(cats):
    cats["Expense"].sort()
    cats["Income"].sort()
    with open(CATEGORY_FILE, "w") as f:
        json.dump(cats, f, indent=2)

def load_accounts():
    if not os.path.exists(ACCOUNT_FILE):
        with open(ACCOUNT_FILE, "w") as f:
            json.dump(DEFAULT_ACCOUNTS, f, indent=2)
    try:
        with open(ACCOUNT_FILE, "r") as f:
            accounts = json.load(f)
        if not isinstance(accounts, list) or not all('name' in acc and 'balance' in acc for acc in accounts):
            accounts = DEFAULT_ACCOUNTS
    except Exception:
        accounts = DEFAULT_ACCOUNTS
    return accounts

def save_accounts(accounts):
    with open(ACCOUNT_FILE, "w") as f:
        json.dump(accounts, f, indent=2)

def update_account_balance(account_name, amount_change):
    accounts = load_accounts()
    updated = False
    for account in accounts:
        if account['name'] == account_name:
            current_balance = float(account.get('balance', 0.00))
            new_balance = current_balance + amount_change
            account['balance'] = round(new_balance, 2)
            updated = True
            break
    
    if updated:
        save_accounts(accounts)
        return True
    return False

def load_data():
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
    else:
        df = pd.DataFrame(columns=['Date','Category','Type','Amount','Notes'])
        df.to_csv(CSV_FILE, index=False)
   
    if 'Date' in df.columns:
        df['Date'] = df['Date'].astype(str).str.replace("'", "")
        try:
            df['Date'] = pd.to_datetime(df['Date'], format='mixed', errors='coerce')
        except Exception:
            df['Date'] = pd.to_datetime(df['Date'], errors='coerce', dayfirst=False)
            
    if 'Amount' in df.columns:
        df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
        
    return df

def save_data(df):
    df = df.reset_index(drop=True)
    df.to_csv(CSV_FILE, index=False)

def safe_date_from_drops(year, month, day):
    try:
        return pd.to_datetime(f"{int(year)}-{int(month)}-{int(day)}", errors='coerce')
    except Exception:
        return pd.NaT