import tkinter as tk
from tkinter import messagebox
from data_manager import load_data, load_categories 
from pages.add_page import create_add_page
from pages.view_page import create_view_page
from pages.settings_page import create_settings_page
from import_export_page import create_import_export_page
from pages.account_manager_page import create_account_manager_page
from pages.analysis import category_page, daily_page, monthly_page, outlier_page, predict_page, summary_page 

APP_BG = "#e6f7ff"
GREEN_BTN = "#4CAF50" 
BLUE_ACTIVE = "#2196F3"

df = load_data()
categories_list = load_categories()
last_analysis_page = "Category" 

root = tk.Tk()
root.title("Student Budget Tracker - Analytics Edition")
root.geometry("1000x720")
root.config(bg=APP_BG)

container = tk.Frame(root, bg=APP_BG)
container.pack(fill="both", expand=True)

frames = {}
refresh_table_funcs = {}
analysis_subframes = {}
analysis_refresh_funcs = {}
analysis_buttons = {}

def show_frame(page_name):
    global df, last_analysis_page
    frame = frames[page_name]
    
    if page_name in ["ViewPage", "AnalysisPage"]:
        new_df = load_data()
        global df
        df = new_df
        
        if page_name == "ViewPage" and "ViewPage" in refresh_table_funcs:
            refresh_table_funcs["ViewPage"]()
        
        elif page_name == "AnalysisPage":
            if last_analysis_page in analysis_refresh_funcs:
                show_analysis(last_analysis_page)
    
    frame.tkraise()

page_names = ["MainMenu", "AddPage", "ViewPage", "SettingsPage", "ImportExportPage", "AccountManagerPage", "AnalysisPage"]
for name in page_names:
    f = tk.Frame(container, bg=APP_BG) 
    f.grid(row=0, column=0, sticky="nsew") 
    frames[name] = f

mm = frames["MainMenu"]
tk.Label(mm, text="Student Budget Tracker", font=("Helvetica", 26, "bold"), bg=APP_BG).pack(pady=(20, 0))
tk.Label(mm, text="By Tom R.", font=("Helvetica", 10), bg=APP_BG).pack(pady=(0, 20))

btn_cfg = {"width":28, "height":2, "padx":5} 
SPACING_Y = 8

def show_add_page():
    frame = frames["AddPage"]
    for widget in frame.winfo_children():
        widget.destroy()
    create_add_page(
        frame,
        df,
        refresh_view_table_func=refresh_table_funcs.get("ViewPage", lambda: None),
        refresh_account_list_func=refresh_table_funcs.get("AccountManagerPage", lambda: None), 
        show_frame=show_frame
    )
    show_frame("AddPage")

tk.Button(mm, text="Add Transaction", command=show_add_page, bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y) 

tk.Button(mm, text="View / Edit Transactions", command=lambda: show_frame("ViewPage"), bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y)

tk.Button(mm, text="Data Analysis & Reports", command=lambda: show_frame("AnalysisPage"), bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y)

tk.Button(mm, text="Import / Export Data", command=lambda: show_frame("ImportExportPage"), bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y)

tk.Button(mm, text="Settings", command=lambda: show_frame("SettingsPage"), bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y) 

tk.Button(mm, text="Exit", command=root.quit, bg="#FFFFFF", **btn_cfg).pack(pady=SPACING_Y * 2) 

view_frame, refresh_view = create_view_page(frames["ViewPage"], df, show_frame)
refresh_table_funcs["ViewPage"] = refresh_view

create_settings_page(
    frame=frames["SettingsPage"],
    df=df,
    refresh_view_table_func=refresh_table_funcs["ViewPage"],
    show_frame=show_frame
)

create_import_export_page(frames["ImportExportPage"], df, show_frame, refresh_table_funcs["ViewPage"])

account_frame, refresh_accounts = create_account_manager_page(
    frame=frames["AccountManagerPage"],
    show_frame=show_frame
)
refresh_table_funcs["AccountManagerPage"] = refresh_accounts 

analysis_frame = frames["AnalysisPage"]
analysis_display_frame = tk.Frame(analysis_frame, width=960, height=500, bg="#FFFFFF") 
analysis_display_frame.pack(pady=10)
analysis_display_frame.pack_propagate(False)

def show_analysis(name):
    global df, last_analysis_page 
    
    last_analysis_page = name 
    
    for btn_name, btn in analysis_buttons.items():
        btn.config(bg="#FFFFFF", fg="black") 
        
    if name in analysis_buttons:
        analysis_buttons[name].config(bg=BLUE_ACTIVE, fg="white")
    
    for f in analysis_subframes.values():
        f.pack_forget()
    f = analysis_subframes[name]
    f.pack(fill="both", expand=True)
    
    analysis_refresh_funcs[name]()

for name, module in [
    ("Category", category_page),
    ("Daily", daily_page),
    ("Monthly", monthly_page),
    ("Outliers", outlier_page),
    ("Predict", predict_page),
    ("Summary", summary_page)
]:
    frame, refresh = module.create_frame(analysis_display_frame, df)
    analysis_subframes[name] = frame
    analysis_refresh_funcs[name] = refresh

btn_frame = tk.Frame(analysis_frame, bg=APP_BG)
btn_frame.pack(pady=10)
btn_cfg2 = {"width":20, "height":2, "padx":3, "pady":3} 

btn1 = tk.Button(btn_frame, text="Category Analysis", command=lambda: show_analysis("Category"), bg="#FFFFFF", **btn_cfg2)
btn1.grid(row=0, column=0)
analysis_buttons["Category"] = btn1

btn2 = tk.Button(btn_frame, text="Daily Analysis", command=lambda: show_analysis("Daily"), bg="#FFFFFF", **btn_cfg2)
btn2.grid(row=0, column=1)
analysis_buttons["Daily"] = btn2

btn3 = tk.Button(btn_frame, text="Monthly Analysis", command=lambda: show_analysis("Monthly"), bg="#FFFFFF", **btn_cfg2)
btn3.grid(row=0, column=2)
analysis_buttons["Monthly"] = btn3

btn4 = tk.Button(btn_frame, text="Outliers", command=lambda: show_analysis("Outliers"), bg="#FFFFFF", **btn_cfg2)
btn4.grid(row=1, column=0)
analysis_buttons["Outliers"] = btn4

btn5 = tk.Button(btn_frame, text="Predict Balance", command=lambda: show_analysis("Predict"), bg="#FFFFFF", **btn_cfg2)
btn5.grid(row=1, column=1)
analysis_buttons["Predict"] = btn5

btn6 = tk.Button(btn_frame, text="Summary", command=lambda: show_analysis("Summary"), bg="#FFFFFF", **btn_cfg2)
btn6.grid(row=1, column=2)
analysis_buttons["Summary"] = btn6

tk.Button(analysis_frame, text="Back to Main Menu", command=lambda: show_frame("MainMenu"), bg="#FFFFFF").pack(pady=8)

show_analysis(last_analysis_page) 
show_frame("MainMenu")
root.mainloop()