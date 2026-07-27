# 📈 Automated Crypto & Stock Trading Dashboard

An interactive, real-time financial market analytics dashboard built with Python, Streamlit, and Plotly. The application fetches live data from the Yahoo Finance API to calculate technical indicators and generate automated trading signals.

---

## 🚀 Key Features

* **Real-Time Data Pipeline:** Connects directly to the `yfinance` API to track current market valuations, pricing deltas, and trading volumes.
* **Algorithmic Technical Indicators:** Performs feature engineering using Pandas `.rolling().mean()` to compute Short-Term (10-day) and Long-Term (30-day) Simple Moving Averages (SMA).
* **Automated Trading Bot Signals:** Utilizes logical conditions based on the moving average crossover strategy to output automated "BUY" or "SELL" signals.
* **Interactive Candlestick Visualizations:** Renders responsive financial candlestick charts powered by `plotly.graph_objects` featuring dark-mode styling similar to TradingView.
* **Data Auditing & Export:** Cleaned historical records with applied technical metrics can be instantly downloaded as a localized CSV file.

---

## 🛠️ Tech Stack & Dependencies

* **Language:** Python 3.x
* **Core Framework:** `streamlit` (Web UI Development)
* **Financial API:** `yfinance` (Live Market Data Tracking)
* **Data Processing:** `pandas`, `numpy`
* **Data Visualization:** `plotly` (Interactive Charting Engine)

---

## 📂 Project Structure

```text
├── app_trading.py          # Main application dashboard script
├── README.md               # Professional project documentation
└── requirements.txt        # Production environment dependencies
```

---

## 💡 How to Run the Dashboard Locally

1. **Clone this repository to your computer:**
   ```bash
   git clone https://github.com
   ```
2. **Install all required libraries:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Launch the web application server:**
   ```bash
   streamlit run app_trading.py
   ```
