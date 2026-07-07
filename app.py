"""
Healthcare Analytics Dashboard
==============================
A Streamlit + Plotly dashboard for exploring patient health data.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# -----------------------------------------------------------------
# PAGE CONFIG
# -----------------------------------------------------------------
st.set_page_config(
    page_title="Healthcare Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------
# CUSTOM CSS
# -----------------------------------------------------------------
st.markdown(
    """
    <style>
    .main { background-color: #f5f7fa; }
    .kpi-card {
        background: white;
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        text-align: center;
        border-left: 6px solid #2E86AB;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: #1b2a4a;
        margin: 0;
    }
    .kpi-label {
        font-size: 13px;
        color: #6b7280;
        margin: 0;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    h1, h2, h3 { color: #1b2a4a; }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------
# HELPER: BMI CATEGORY
# -----------------------------------------------------------------
def bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def bp_category(systolic, diastolic):
    if systolic < 120 and diastolic < 80:
        return "Normal"
    elif systolic < 130 and diastolic < 80:
        return "Elevated"
    elif systolic < 140 or diastolic < 90:
        return "Hypertension Stage 1"
    else:
        return "Hypertension Stage 2"


# -----------------------------------------------------------------
# HELPER: GENERATE SAMPLE DATA (used if no file is uploaded)
# -----------------------------------------------------------------
@st.cache_data
def generate_sample_data(n=500):
    rng = np.random.default_rng(42)
    genders = rng.choice(["Male", "Female"], size=n, p=[0.48, 0.52])
    ages = rng.integers(1, 90, size=n)
    diseases = rng.choice(
        ["Diabetes", "Hypertension", "Heart Disease", "Asthma", "Obesity", "None"],
        size=n,
        p=[0.15, 0.20, 0.10, 0.10, 0.10, 0.35],
    )
    heights_cm = rng.normal(168, 10, size=n)
    weights_kg = rng.normal(72, 15, size=n)
    bmi = weights_kg / ((heights_cm / 100) ** 2)
    systolic = rng.normal(125, 15, size=n).round().astype(int)
    diastolic = rng.normal(80, 10, size=n).round().astype(int)
    cholesterol = rng.normal(190, 30, size=n).round().astype(int)

    df = pd.DataFrame(
        {
            "PatientID": [f"P{1000+i}" for i in range(n)],
            "Age": ages,
            "Gender": genders,
            "Height_cm": heights_cm.round(1),
            "Weight_kg": weights_kg.round(1),
            "BMI": bmi.round(1),
            "Systolic_BP": systolic,
            "Diastolic_BP": diastolic,
            "Cholesterol": cholesterol,
            "Disease": diseases,
        }
    )
    return df


# -----------------------------------------------------------------
# SIDEBAR: DATA UPLOAD
# -----------------------------------------------------------------
st.sidebar.title("🏥 Healthcare Dashboard")
st.sidebar.markdown("### 📤 Upload Patient Data")

uploaded_file = st.sidebar.file_uploader(
    "Upload a CSV file", type=["csv"], help="Expected columns: Age, Gender, BMI (or Height/Weight), Systolic_BP, Diastolic_BP, Disease"
)

use_sample = st.sidebar.checkbox("Use sample demo data instead", value=(uploaded_file is None))

if uploaded_file is not None and not use_sample:
    try:
        df = pd.read_csv(uploaded_file)
        st.sidebar.success(f"Loaded {len(df)} records from uploaded file ✅")
    except Exception as e:
        st.sidebar.error(f"Error reading file: {e}")
        df = generate_sample_data()
else:
    df = generate_sample_data()
    st.sidebar.info("Showing sample demo data (500 patients)")

# -----------------------------------------------------------------
# DATA PREPARATION / VALIDATION
# -----------------------------------------------------------------
# Compute BMI if Height/Weight given but BMI missing
if "BMI" not in df.columns and {"Height_cm", "Weight_kg"}.issubset(df.columns):
    df["BMI"] = df["Weight_kg"] / ((df["Height_cm"] / 100) ** 2)

required_cols = ["Age", "Gender", "BMI", "Systolic_BP", "Diastolic_BP", "Disease"]
missing_cols = [c for c in required_cols if c not in df.columns]

if missing_cols:
    st.error(
        f"⚠️ Uploaded file is missing required columns: {missing_cols}. "
        f"Falling back to sample data so the dashboard can still render."
    )
    df = generate_sample_data()

df["BMI_Category"] = df["BMI"].apply(bmi_category)
df["BP_Category"] = df.apply(lambda r: bp_category(r["Systolic_BP"], r["Diastolic_BP"]), axis=1)

# -----------------------------------------------------------------
# SIDEBAR: FILTERS
# -----------------------------------------------------------------
st.sidebar.markdown("### 🔍 Filters")

age_range = st.sidebar.slider(
    "Age range", int(df["Age"].min()), int(df["Age"].max()),
    (int(df["Age"].min()), int(df["Age"].max()))
)

gender_options = st.sidebar.multiselect(
    "Gender", options=sorted(df["Gender"].unique()), default=sorted(df["Gender"].unique())
)

disease_options = st.sidebar.multiselect(
    "Disease", options=sorted(df["Disease"].unique()), default=sorted(df["Disease"].unique())
)

filtered_df = df[
    (df["Age"].between(age_range[0], age_range[1]))
    & (df["Gender"].isin(gender_options))
    & (df["Disease"].isin(disease_options))
]

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit + Plotly")

# -----------------------------------------------------------------
# MAIN TITLE
# -----------------------------------------------------------------
st.title("🏥 Healthcare Analytics Dashboard")
st.markdown("Interactive overview of patient demographics, vitals, and disease trends.")

if filtered_df.empty:
    st.warning("No records match the selected filters. Adjust filters in the sidebar.")
    st.stop()

# -----------------------------------------------------------------
# KPI CARDS
# -----------------------------------------------------------------
total_patients = len(filtered_df)
avg_age = filtered_df["Age"].mean()
avg_bmi = filtered_df["BMI"].mean()
avg_sys = filtered_df["Systolic_BP"].mean()
avg_dia = filtered_df["Diastolic_BP"].mean()
pct_male = (filtered_df["Gender"] == "Male").mean() * 100
pct_disease = (filtered_df["Disease"] != "None").mean() * 100

kpi_cols = st.columns(6)
kpis = [
    ("Total Patients", f"{total_patients:,}"),
    ("Avg Age", f"{avg_age:.1f} yrs"),
    ("Avg BMI", f"{avg_bmi:.1f}"),
    ("Avg BP", f"{avg_sys:.0f}/{avg_dia:.0f}"),
    ("% Male", f"{pct_male:.1f}%"),
    ("With a Diagnosis", f"{pct_disease:.1f}%"),
]

for col, (label, value) in zip(kpi_cols, kpis):
    with col:
        st.markdown(
            f"""
            <div class="kpi-card">
                <p class="kpi-value">{value}</p>
                <p class="kpi-label">{label}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown("<br>", unsafe_allow_html=True)

# -----------------------------------------------------------------
# TABS
# -----------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["👥 Age Distribution", "🦠 Disease Distribution", "⚖️ BMI Analysis", "❤️ Blood Pressure", "⚧ Gender Analysis"]
)

# --- TAB 1: AGE DISTRIBUTION ---
with tab1:
    c1, c2 = st.columns([2, 1])
    with c1:
        fig_age = px.histogram(
            filtered_df, x="Age", nbins=20, color="Gender",
            title="Age Distribution by Gender",
            color_discrete_map={"Male": "#2E86AB", "Female": "#E63946"},
            barmode="overlay", opacity=0.75,
        )
        fig_age.update_layout(bargap=0.05)
        st.plotly_chart(fig_age, use_container_width=True)
    with c2:
        bins = [0, 18, 35, 50, 65, 120]
        labels = ["0-17", "18-34", "35-49", "50-64", "65+"]
        filtered_df["Age_Group"] = pd.cut(filtered_df["Age"], bins=bins, labels=labels, right=False)
        age_group_counts = filtered_df["Age_Group"].value_counts().reindex(labels)
        fig_age_pie = px.pie(
            values=age_group_counts.values, names=age_group_counts.index,
            title="Age Group Share", hole=0.45,
        )
        st.plotly_chart(fig_age_pie, use_container_width=True)

# --- TAB 2: DISEASE DISTRIBUTION ---
with tab2:
    c1, c2 = st.columns(2)
    with c1:
        disease_counts = filtered_df["Disease"].value_counts()
        fig_disease = px.bar(
            x=disease_counts.index, y=disease_counts.values,
            title="Disease Case Counts",
            labels={"x": "Disease", "y": "Number of Patients"},
            color=disease_counts.index,
        )
        st.plotly_chart(fig_disease, use_container_width=True)
    with c2:
        fig_disease_pie = px.pie(
            values=disease_counts.values, names=disease_counts.index,
            title="Disease Share", hole=0.4,
        )
        st.plotly_chart(fig_disease_pie, use_container_width=True)

    st.markdown("#### Disease Prevalence by Age Group")
    if "Age_Group" not in filtered_df.columns:
        bins = [0, 18, 35, 50, 65, 120]
        labels = ["0-17", "18-34", "35-49", "50-64", "65+"]
        filtered_df["Age_Group"] = pd.cut(filtered_df["Age"], bins=bins, labels=labels, right=False)
    cross = pd.crosstab(filtered_df["Age_Group"], filtered_df["Disease"])
    fig_cross = px.bar(cross, barmode="stack", title="Disease Distribution Across Age Groups")
    st.plotly_chart(fig_cross, use_container_width=True)

# --- TAB 3: BMI ANALYSIS ---
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        fig_bmi_hist = px.histogram(
            filtered_df, x="BMI", nbins=25, color="BMI_Category",
            title="BMI Distribution",
            category_orders={"BMI_Category": ["Underweight", "Normal", "Overweight", "Obese"]},
        )
        st.plotly_chart(fig_bmi_hist, use_container_width=True)
    with c2:
        bmi_counts = filtered_df["BMI_Category"].value_counts().reindex(
            ["Underweight", "Normal", "Overweight", "Obese"]
        ).fillna(0)
        fig_bmi_pie = px.pie(
            values=bmi_counts.values, names=bmi_counts.index,
            title="BMI Category Share", hole=0.4,
            color=bmi_counts.index,
            color_discrete_map={
                "Underweight": "#f4a261", "Normal": "#2a9d8f",
                "Overweight": "#e9c46a", "Obese": "#e63946",
            },
        )
        st.plotly_chart(fig_bmi_pie, use_container_width=True)

    fig_bmi_age = px.scatter(
        filtered_df, x="Age", y="BMI", color="BMI_Category", trendline=None,
        title="BMI vs Age", hover_data=["Gender", "Disease"],
    )
    st.plotly_chart(fig_bmi_age, use_container_width=True)

# --- TAB 4: BLOOD PRESSURE ANALYSIS ---
with tab4:
    c1, c2 = st.columns(2)
    with c1:
        fig_bp_scatter = px.scatter(
            filtered_df, x="Systolic_BP", y="Diastolic_BP", color="BP_Category",
            title="Systolic vs Diastolic BP", hover_data=["Age", "Gender"],
            color_discrete_map={
                "Normal": "#2a9d8f", "Elevated": "#e9c46a",
                "Hypertension Stage 1": "#f4a261", "Hypertension Stage 2": "#e63946",
            },
        )
        st.plotly_chart(fig_bp_scatter, use_container_width=True)
    with c2:
        bp_counts = filtered_df["BP_Category"].value_counts()
        fig_bp_bar = px.bar(
            x=bp_counts.index, y=bp_counts.values, title="Blood Pressure Category Counts",
            labels={"x": "Category", "y": "Number of Patients"}, color=bp_counts.index,
        )
        st.plotly_chart(fig_bp_bar, use_container_width=True)

    fig_bp_box = px.box(
        filtered_df, x="Gender", y="Systolic_BP", color="Gender",
        title="Systolic BP Distribution by Gender",
    )
    st.plotly_chart(fig_bp_box, use_container_width=True)

# --- TAB 5: GENDER ANALYSIS ---
with tab5:
    c1, c2 = st.columns(2)
    with c1:
        gender_counts = filtered_df["Gender"].value_counts()
        fig_gender_pie = px.pie(
            values=gender_counts.values, names=gender_counts.index,
            title="Gender Split", hole=0.45,
            color_discrete_map={"Male": "#2E86AB", "Female": "#E63946"},
        )
        st.plotly_chart(fig_gender_pie, use_container_width=True)
    with c2:
        gender_disease = pd.crosstab(filtered_df["Gender"], filtered_df["Disease"])
        fig_gender_disease = px.bar(
            gender_disease, barmode="group", title="Disease Counts by Gender",
        )
        st.plotly_chart(fig_gender_disease, use_container_width=True)

    fig_gender_bmi = px.violin(
        filtered_df, x="Gender", y="BMI", color="Gender", box=True, points="all",
        title="BMI Distribution by Gender",
        color_discrete_map={"Male": "#2E86AB", "Female": "#E63946"},
    )
    st.plotly_chart(fig_gender_bmi, use_container_width=True)

# -----------------------------------------------------------------
# RAW DATA TABLE
# -----------------------------------------------------------------
st.markdown("---")
with st.expander("📋 View Filtered Raw Data"):
    st.dataframe(filtered_df, use_container_width=True)
    csv = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Download filtered data as CSV", data=csv,
        file_name="filtered_patient_data.csv", mime="text/csv",
    )

st.markdown(
    """
    <div style="text-align:center; color:#9ca3af; margin-top:30px; font-size:13px;">
        Healthcare Analytics Dashboard • Built with Streamlit & Plotly
    </div>
    """,
    unsafe_allow_html=True,
)
