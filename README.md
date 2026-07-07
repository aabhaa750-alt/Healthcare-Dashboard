# 🏥 Healthcare Analytics Dashboard

A full-featured **Streamlit + Plotly** dashboard for exploring patient health data:
patient data upload, age distribution, disease distribution, BMI analysis,
blood pressure analysis, gender analysis, and KPI cards.

---

## 📁 Project Structure

```
healthcare_dashboard/
├── app.py                        # Main Streamlit application
├── requirements.txt               # Python dependencies
├── README.md                      # This file
└── data/
    └── sample_patient_data.csv    # Sample dataset (500 patients) for demo/testing
```

---

## ✅ Prerequisites

- **macOS** (MacBook) with Terminal
- **Python 3.9+** installed (check with `python3 --version`)
- **VS Code** installed, with the **Python extension** (from the Extensions marketplace)

If you don't have Python, install it first:
```bash
brew install python3
```

---

## 🚀 Step-by-Step Execution (VS Code on MacBook)

### Step 1 — Unzip and open the project
1. Unzip `healthcare_dashboard.zip` to a folder, e.g. your Desktop.
2. Open **VS Code** → `File > Open Folder...` → select the `healthcare_dashboard` folder.

### Step 2 — Open the integrated terminal
- In VS Code: `Terminal > New Terminal` (or press `` Ctrl + ` ``).

### Step 3 — Create a virtual environment (recommended)
```bash
python3 -m venv venv
source venv/bin/activate
```
Your terminal prompt should now show `(venv)` at the start.

### Step 4 — Install dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 5 — Run the Streamlit app
```bash
streamlit run app.py
```

### Step 6 — View in your browser (localhost)
- Streamlit will automatically open your default browser at:
  ```
  http://localhost:8501
  ```
- If it doesn't open automatically, copy that URL into your browser manually.
- You'll see the **Healthcare Analytics Dashboard** with KPI cards, charts, and filters.

### Step 7 — Upload your own data (optional)
- In the left sidebar, click **"Upload a CSV file"** and choose your own patient dataset.
- Uncheck **"Use sample demo data instead"** to switch to your uploaded file.
- Required columns (case-sensitive):
  | Column | Type | Example |
  |---|---|---|
  | `Age` | int | 45 |
  | `Gender` | string | Male / Female |
  | `BMI` (or `Height_cm` + `Weight_kg`) | float | 24.5 |
  | `Systolic_BP` | int | 120 |
  | `Diastolic_BP` | int | 80 |
  | `Disease` | string | Diabetes / Hypertension / None ... |

  A ready-to-use sample file is included at `data/sample_patient_data.csv` — try
  uploading that first to see the expected format.

### Step 8 — Stop the app
- In the VS Code terminal, press `Ctrl + C` to stop the Streamlit server.
- Deactivate the virtual environment when done:
  ```bash
  deactivate
  ```

---

## 📊 Dashboard Features

| Feature | Description |
|---|---|
| **Patient Data Upload** | Upload any CSV, or use built-in sample data of 500 patients |
| **KPI Cards** | Total patients, avg age, avg BMI, avg BP, % male, % with a diagnosis |
| **Age Distribution** | Histogram by gender + age-group pie chart |
| **Disease Distribution** | Bar chart, pie chart, and disease-by-age-group stacked chart |
| **BMI Analysis** | Histogram by BMI category, category pie chart, BMI vs Age scatter |
| **Blood Pressure Analysis** | Systolic vs diastolic scatter, BP category counts, BP by gender boxplot |
| **Gender Analysis** | Gender split pie, disease-by-gender bar chart, BMI-by-gender violin plot |
| **Sidebar Filters** | Filter by age range, gender, and disease — all charts update live |
| **Data Export** | Download the currently filtered dataset as CSV |

---

## 🛠 Troubleshooting

- **`streamlit: command not found`** → Make sure the virtual environment is activated
  (`source venv/bin/activate`) and dependencies are installed.
- **Port already in use** → Run `streamlit run app.py --server.port 8502` to use a different port.
- **CSV upload errors** → Ensure your CSV has the required columns listed in Step 7.
- **Blank charts** → Check that your filters (age range, gender, disease) aren't excluding all rows.

---

## 📦 Tech Stack
- [Streamlit](https://streamlit.io/) — web app framework
- [Plotly Express](https://plotly.com/python/plotly-express/) — interactive charts
- [Pandas](https://pandas.pydata.org/) / [NumPy](https://numpy.org/) — data processing
