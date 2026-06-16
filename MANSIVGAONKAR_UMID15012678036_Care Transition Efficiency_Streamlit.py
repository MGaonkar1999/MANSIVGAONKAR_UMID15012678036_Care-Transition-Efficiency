# app.py
import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Care Pipeline Analytics", layout="wide")

# -------------------------------
# 🔷 Load Data
# -------------------------------
@st.cache_data
def load_data():
    ct = pd.read_csv("C_T_E_&_P_O_A.csv", index_col=0, parse_dates=True)

    # Throughput
    ct["Throughput"] = ct["Discharges"] / ct["Apprehended"]
    
    return ct

ct = load_data()

st.write("Dataset Preview")
st.dataframe(ct)

# -------------------------------
# 🔷 Sidebar Controls
# -------------------------------
st.sidebar.header("Controls")

# Date filter
date_range = st.sidebar.date_input("Select Date Range",[ct.index.min(), ct.index.max()])

# Metric toggle
metric_choice = st.sidebar.selectbox("Select Ratio Metric",["Transfer_Efficiency", "Discharge_Efficiency", "Throughput"])

# Threshold slider
threshold = st.sidebar.slider("Alert Threshold", 0.0, 1.0, 0.5)

# Apply filters

# Ensure two dates exist
if len(date_range) == 2:
    start_date, end_date = date_range

    filtered = ct[
        (ct.index >= pd.to_datetime(start_date)) &
        (ct.index <= pd.to_datetime(end_date))
    ]
else:
    st.warning("Please select a valid date range")
    filtered = ct.copy()

# -------------------------------
# 🔷 1. Care Pipeline Flow Visualization
# -------------------------------
st.title("Care Pipeline Analytics Dashboard")

st.subheader("Care Pipeline Flow")

fig, ax = plt.subplots(figsize=(10,5))

for col in ["Apprehended", "CBP_custody", "Transfers", "HHS_care", "Discharges"]:
    sns.lineplot(data=ct, x=ct.index, y=col, label=col, ax=ax)

plt.xticks(rotation=45)
st.pyplot(fig)

# -------------------------------
# 🔷 2. Efficiency Panels
# -------------------------------
st.subheader("Efficiency Metrics")

col1, col2, col3 = st.columns(3)

col1.metric("Transfer Efficiency", round(filtered["Transfer_Efficiency"].mean(), 2))
col2.metric("Discharge Efficiency", round(filtered["Discharge_Efficiency"].mean(), 2))
col3.metric("Throughput", round(filtered["Throughput"].mean(), 2))

# -------------------------------
# 🔷 3. Bottleneck Detection
# -------------------------------
st.subheader("Bottleneck Detection")

fig, ax = plt.subplots(figsize=(10,4))

# Backlog line
sns.lineplot(
    data=filtered,
    x=filtered.index,
    y="Cumulative_backlog",
    ax=ax
)

# Reference line (0 = balanced system)
ax.axhline(0, linestyle="--", color="red")

ax.set_title("Backlog Trend")
ax.set_xlabel("Date")
ax.set_ylabel("Backlog")

plt.xticks(rotation=45)
st.pyplot(fig)

# -------------------------------
# 🔷 4. Outcome Trend Analysis
# -------------------------------
st.subheader("Outcome Trends")
fig, ax = plt.subplots(figsize=(10,5))

# Discharge line
sns.lineplot(
    data=filtered,
    x=filtered.index,
    y="Discharges",
    label="HHS Discharges",
    ax=ax
)

# Transfers line
sns.lineplot(
    data=filtered,
    x=filtered.index,
    y="Transfers",
    label="CBP → HHS Transfers",
    ax=ax
)

ax.set_title("Discharge vs Transfers")
ax.set_xlabel("Date")
ax.set_ylabel("Children")

plt.xticks(rotation=45)
st.pyplot(fig)

# -------------------------------
# 🔷 Footer Insights
# -------------------------------
st.subheader("Insights")

st.write("""
- 📈 Rising backlog indicates system stress  
- ⚡ High transfer efficiency = faster CBP → HHS movement  
- 🔁 Throughput < 1 = backlog accumulation  
- 🚨 Alerts triggered when metrics fall below threshold  
""")