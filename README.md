# 📊 KPI Dashboard — Streamlit + Plotly + TextBlob

A KPI dashboard with sales metrics (revenue, profit, margin, order volume) and
customer sentiment analysis (TextBlob) on top of a glassmorphism dark UI.

## Project Structure

```
kpi_dashboard/
├── app.py                      # Main Streamlit app (run this)
├── generate_data.py            # Creates the sample dataset (run once first)
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── utils/
│   └── sentiment_analysis.py   # TextBlob helper functions
└── data/
    └── sample_data.csv         # Created after running generate_data.py
```

---

## Step-by-Step: Run in VS Code (Windows)

### 1. Unzip and open the project
- Unzip `kpi_dashboard.zip` anywhere, e.g. `C:\Users\<you>\Projects\kpi_dashboard`
- Open VS Code → File → Open Folder → select `kpi_dashboard`

### 2. Open a terminal in VS Code
- Menu: **Terminal → New Terminal** (or `` Ctrl + ` ``)

### 3. (Recommended) Create a virtual environment
```powershell
python -m venv venv
venv\Scripts\activate
```
> If PowerShell blocks activation with an execution-policy error, run this once
> (in the same terminal) and try again:
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> ```

You should see `(venv)` appear at the start of the terminal prompt once activated.

### 4. Install dependencies
```powershell
pip install -r requirements.txt
```
> If `pip` fails compiling a wheel, upgrade pip first: `python -m pip install --upgrade pip`, then retry.

### 5. Generate the sample dataset
```powershell
python generate_data.py
```
This creates `data/sample_data.csv` (600 rows of synthetic orders + customer feedback).
Replace this file with your own CSV any time — just keep the same column names.

### 6. Run the app
```powershell
streamlit run app.py
```

### 7. View it in your browser
VS Code / Streamlit will print a **Local URL**, typically:
```
http://localhost:8501
```
It usually opens automatically. If not, `Ctrl+Click` the link in the terminal,
or paste it into your browser manually.

To stop the app: go back to the terminal and press `Ctrl + C`.

---

## What's in the Dashboard

| Tab | Contents |
|---|---|
| **📈 Sales Trends** | Weekly revenue vs profit line chart, revenue share by channel (donut), monthly order volume |
| **🌍 Regional & Product** | Revenue by region (bar), revenue vs profit by product (bubble), region×product heatmap |
| **💬 Sentiment Analysis** | Sentiment distribution (donut), polarity histogram, average sentiment by product, a **live text box** where you can type any sentence and get an instant TextBlob polarity score, and a table of recent feedback |
| **🗂️ Raw Data** | Full filtered table + CSV download button |

**Sidebar filters:** date range, region, product, channel — everything on the
page updates live.

**KPI cards at the top:** Total Revenue, Total Profit, Profit Margin %, Total
Orders, Avg Order Value, Avg Satisfaction, Avg Sentiment Score, % Positive Feedback.

---

## Using Your Own Data

Replace `data/sample_data.csv` with your own file that has these columns:

| Column | Type | Notes |
|---|---|---|
| order_id | text | unique id |
| order_date | date (YYYY-MM-DD) | |
| region | text | |
| product | text | |
| channel | text | |
| unit_price | number | |
| quantity | number | |
| revenue | number | |
| cost | number | |
| profit | number | |
| customer_satisfaction | number (1–5) | |
| customer_feedback | text | free-text feedback used for sentiment |

If your columns are named differently, just update the references in `app.py`
(they're plain pandas column names, easy to find-and-replace).

---

## Common Issues (Windows)

| Problem | Fix |
|---|---|
| `streamlit: command not found` | Make sure the virtual environment is activated — you should see `(venv)` in the prompt |
| PowerShell blocks `venv\Scripts\activate` | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once, then retry |
| Port 8501 already in use | Run `streamlit run app.py --server.port 8502` and open `http://localhost:8502` |
| `pip install` fails on a wheel | Run `python -m pip install --upgrade pip setuptools wheel` first, then re-run `pip install -r requirements.txt` |
| TextBlob missing corpora warning | Not required for polarity scoring used here, but if you want full NLTK corpora: `python -m textblob.download_corpora` |

---

## Next Step: Deploy (Optional)

Once it runs locally, you can push this folder to a GitHub repo (e.g.
`Piyushmittal20/kpi-dashboard`) and deploy for free on
[Streamlit Community Cloud](https://streamlit.io/cloud) by pointing it at
`app.py` in that repo.
