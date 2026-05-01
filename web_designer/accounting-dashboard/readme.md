# Accounting Dashboard 📊

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-active-success)

**Author:** Esteban Selvaggi

An interactive, automated dashboard for managing and visualizing accounting and financial data. This tool extracts transactions from multiple banking sources (PDF statements) and official invoices, aggregates them into a unified financial model, and generates a portable HTML dashboard for easy analysis.

## ✨ Key Features

- **Multi-Source Extraction:** Automatically parses PDF statements from various entities:
  - Official Invoices (e.g., ARCA/AFIP)
  - Bank Statements (e.g., Santander, Credicoop)
  - Fintechs (e.g., MercadoPago)
  - Remittances (e.g., Western Union)
- **Intelligent Categorization:** Automatically classifies income, expenses, credit card payments, and own-account transfers based on semantic rules.
- **Client Matching:** Reconciles incoming bank transfers with issued official invoices to identify missing payments or unmatched receipts.
- **Static HTML Generation:** Outputs a single, portable `index.html` file containing all data and visualizations. No backend server required to view the results!
- **Privacy First:** Processes all your financial PDFs locally on your machine. No data is sent to external servers.

## 🚀 Prerequisites

- Python 3.8 or higher
- `pip` package manager

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/selvaggiesteban/accounting-dashboard.git
   cd accounting-dashboard
   ```

2. **Install dependencies:**
   It is recommended to use a virtual environment.
   ```bash
   pip install -r requirements.txt
   ```

## 📁 Folder Structure & Data Setup

Before running the script, place your PDF files into their respective directories inside the `data/` folder. The application will automatically create these folders if they don't exist when run for the first time.

```text
accounting-dashboard/
├── data/                      # Place your PDFs here!
│   ├── arca_invoices/         # Official invoice PDFs
│   ├── santander_statements/  # Santander bank PDFs
│   ├── mercadopago_statements/# MercadoPago PDFs
│   ├── credicoop_statements/  # Credicoop bank PDFs
│   └── western_union/         # Western Union receipt PDFs
├── src/                       # Core logic (Comments in Spanish)
│   ├── extractors.py          # PDF parsing logic
│   ├── processors.py          # Categorization and aggregation
│   └── generator.py           # HTML templating injection
├── templates/
│   └── index.html             # Base dashboard UI
├── main.py                    # Entry point
├── .env.template              # Environment variables template
└── requirements.txt
```

## 💻 Usage

1. Ensure your PDF statements are placed in the correct subfolders within `data/`.
2. Run the main script:
   ```bash
   python main.py
   ```
3. The script will output its progress to the console. Once finished, it will generate an `index.html` file in the root directory.
4. Open `index.html` in any modern web browser to view your dashboard.

## ⚙️ Customization

If you need to adapt the logic for your own specific accounts or business rules, you can modify `src/processors.py`. 

- **Custom Categories:** Update the `classify_movement` function to add new transaction types.
- **Own Transfers:** Update the `own_keywords` list in `src/processors.py` with your name or identifiers to correctly identify transfers between your own accounts.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
