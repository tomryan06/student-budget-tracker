\# Student Budget Tracker



This is a standalone desktop application designed to help students manage their finances, track income and expenses across multiple bank accounts, and forecast their financial stability. Because it's been packaged as a `.exe` file, this program requires no pre-installation of Python or any of its libraries. This app currently only works for \*\*Windows\*\* operating systems.



Key Features



\* \*\*Zero Setup Required\*\*: Download the executable (`.exe` for Windows) and run it. All data is saved automatically in a secure, hidden folder.

\* \*\*Multi-Account Tracking:\*\* Manage and view balances across different accounts (e.g., Checking, Savings).

\* \*\*Dynamic Categories:\*\* Transaction categories are split by type (Income vs. Expense) and can be fully customized in the Settings menu.

\* \*\*Flexible Currency:\*\* Change the displayed currency symbol instantly via Settings (default is £).

\* \*\*Analytics Hub:\*\* Gain insights with data visualisation:

&nbsp;   \* \*\*Category Analysis:\*\* Pie charts showing the breakdown of both Income and Expense spending.

&nbsp;   \* \*\*Monthly Trends:\*\* Visualizations of cash flow to spot high spending.

&nbsp;   \* \*\*Runway Forecasting:\*\* Predicts how long your current account balance will last based on your average monthly net flow.

&nbsp;   \* \*\*Outlier Detection:\*\* Displays transactions that are statistical outliers.



\## How to Run the Application



The application is distributed as a single, portable executable file.



1\.  \*\*Download:\*\* Obtain the latest `StudentBudgetTracker.exe` file (or the `.app` file for macOS) from the project's distribution source.

2\.  \*\*Run:\*\* Double-click the file.



The application's data files (`budget\_data.csv`, `accounts.json`, and `currency.json`) are automatically created and stored in a hidden folder to keep your desktop/download directory clean:



| Operating System | Data Location |

| :--- | :--- |

| \*\*Windows\*\* | `%APPDATA%\\Local\\StudentBudgetTracker` |



\## Development \& Code Architecture



This section is for developers and those who are interested in the source code.



The Student Budget Tracker is organized into a \*\*modular structure\*\*, separating the application's concerns (Data, Logic, and Presentation) into distinct files. This makes the code easier to maintain, debug, and expand.



| File/Folder | Purpose \& Key Responsibilities |

| :--- | :--- |

| \*\*`main.py`\*\* | \*\*Application Entry Point \& Controller.\*\* Initializes the Tkinter window, loads the initial data, sets up the main navigation logic (`show\_frame`), and registers all sub-pages and their refresh functions. |

| \*\*`data\_manager.py`\*\* | \*\*Data Persistence and Core Helpers.\*\* Contains functions to load and save all persistent data (`budget\_data.csv`, `accounts.json`, `categories.json`, `currency.json`). Also handles file paths using `appdirs` for cross-platform data storage. |

| \*\*`import\_export\_page.py`\*\* | Handles the \*\*Import/Export\*\* frame logic, allowing users to back up, export, or merge transaction data via CSV files. |

| \*\*`pages/`\*\* | \*\*Top-Level Navigation Frames.\*\* Contains the primary pages accessible from the main menu. |

| \*\*`pages/add\_page.py`\*\* | Manages the \*\*Add Transaction\*\* form. Includes logic for date/amount validation, dynamically loading categories based on transaction type (Income/Expense), and updating account balances upon transaction submission. |

| \*\*`pages/view\_page.py`\*\* | Manages the \*\*View/Edit Transactions\*\* table. Handles loading, sorting, currency display, and the logic for editing and deleting individual records. |

| \*\*`pages/settings\_page.py`\*\* | Manages settings. Contains the GUI and logic for customizing \*\*categories\*\* (split by type) and changing the \*\*currency symbol\*\*. |

| \*\*`pages/account\_manager\_page.py`\*\* | Manages the creation, updating, and deletion of user accounts, and displays balances in a standard `Treeview` table. |

| \*\*`pages/analysis/`\*\* | \*\*The Analytics Hub Modules.\*\* Each module creates a self-contained plotting frame and loads fresh data on refresh. |

| \*\*`pages/analysis/predict\_page.py`\*\* | Implements the \*\*Runway Forecast\*\*. Calculates average monthly net flow, retrieves the total net worth from all accounts, and plots the cumulative balance trend. |

| \*\*`pages/analysis/category\_page.py`\*\* | Generates two \*\*pie charts\*\* side-by-side to visualize the breakdown of \*\*Income\*\* and \*\*Expense\*\* by category. |

| \*\*`pages/analysis/monthly\_page.py`\*\* | Generates a \*\*bar chart\*\* comparing total Income vs. total Expense for each month. |

| \*\*`pages/analysis/summary\_page.py`\*\* | Displays simple lifetime metrics in a `Treeview` table (Total Income, Total Expense, Net Balance). |

| \*\*`pages/analysis/daily\_page.py`\*\* | Plots a line graph showing the \*\*Daily Total Transaction\*\* amount over the application's history. |

| \*\*`pages/analysis/outlier\_page.py`\*\* | Lists transactions whose amounts fall outside the normal range (5th to 95th percentile) to highlight unusual spending. |

