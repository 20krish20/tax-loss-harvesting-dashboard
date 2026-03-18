# Tax-Loss Harvesting Dashboard

An interactive portfolio analytics dashboard built with **Python**, **Plotly Dash**, and **Pandas** — designed to help financial advisors identify tax-loss harvesting opportunities across direct-indexing portfolios.

> Built as a portfolio project demonstrating investment analytics engineering skills relevant to direct indexing platforms (e.g. Vanguard Personalized Indexing).

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Dash](https://img.shields.io/badge/Plotly%20Dash-2.16%2B-informational)
![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-green)

---

## What It Does

- **Flags harvest candidates** — positions with unrealized losses exceeding a configurable threshold
- **Estimates tax savings** — based on a user-adjustable marginal tax rate (10 – 45%)
- **Interactive bar chart** — visualizes unrealized G/L per ticker, color-coded by action
- **Action breakdown pie chart** — proportion of Harvest / Watch / Hold positions
- **Filterable data table** — sortable, filterable position-level view with cost basis, market value, G/L $, G/L %
- **4 KPI cards** — portfolio value, total G/L, harvestable losses, estimated tax savings

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web framework | Plotly Dash |
| Charting | Plotly Graph Objects |
| Data processing | Pandas |
| Production server | Gunicorn |
| Deployment-ready | Render / Heroku (Procfile included) |

---

## Project Structure

```
tax-loss-harvesting/
├── app.py              # Dash layout + all callbacks
├── data/
│   ├── __init__.py
│   └── portfolio.py    # Data layer: positions, computations, filtering
├── requirements.txt
├── Procfile            # For Render / Heroku deployment
└── README.md
```

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/tax-loss-harvesting.git
cd tax-loss-harvesting
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the app

```bash
python app.py
```

Open **http://127.0.0.1:8050** in your browser.

---

## Key Concepts Demonstrated

### Tax-Loss Harvesting
Selling securities at a loss to offset capital gains elsewhere in the portfolio, reducing the investor's tax bill. The harvested position is replaced with a correlated (but not "substantially identical") security to maintain market exposure — a core feature of direct indexing platforms.

### Action Classification Logic (`data/portfolio.py`)

```python
def classify(unrealized_gl):
    if unrealized_gl < -500:   return "harvest"   # Strong candidate
    elif unrealized_gl < 0:    return "watch"      # Monitor
    else:                      return "hold"        # Profitable
```

### Estimated Tax Savings

```
tax_savings = abs(total_harvestable_losses) × marginal_tax_rate
```

---

## Extending This Project

Some ideas for taking this further:

- **Live prices** — replace static prices with `yfinance` API calls
- **Wash-sale rule check** — flag positions purchased within 30 days
- **Replacement security suggestion** — suggest correlated ETFs for harvested positions
- **AWS integration** — serve portfolio data from S3 / DynamoDB
- **Historical harvesting log** — track past harvests in a database

---

## Disclaimer

This dashboard uses **simulated data** for demonstration purposes only. It is **not investment or tax advice**. Consult a qualified financial and tax professional before making investment decisions.

---

## Author

**Krishnendra Tomar**  
MS Data Science, University of Maryland  
[LinkedIn](https://linkedin.com/in/krishnendrasinghtomar) · [GitHub](https://github.com/20krish20)
