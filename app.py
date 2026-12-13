import os
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ensure light theme configuration exists
os.makedirs(".streamlit", exist_ok=True)
with open(".streamlit/config.toml", "w") as f:
    f.write('[theme]\nbase="light"\n')

# Page Configuration
st.set_page_config(
    page_title="Order Delivery Dashboard",
    layout="wide"
)

# Title and Description
st.title("Order Delivery Analysis")
st.markdown(
    "This dashboard provides insights into order deliveries, delivery times, "
    "and order amounts across different cities and time slots."
)

# Load and Clean Data
@st.cache_data
def load_data():
    df = pd.read_csv('/content/aPvKKS.csv')
    df.drop_duplicates(inplace=True)
    df['City'] = df['City'].astype(str).str.strip().str.title()
    df['Time_Slot'] = df['Time_Slot'].astype(str).str.strip().str.title()
    df['Status'] = df['Status'].astype(str).str.strip().str.title()
    df['Delivery_Min'] = pd.to_numeric(df['Delivery_Min'], errors='coerce')
    df['Order_Amount'] = pd.to_numeric(df['Order_Amount'], errors='coerce')
    return df

try:
    data = load_data()
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

# Sidebar Filters
st.sidebar.header("Filter Options")

cities = ["All"] + sorted(data['City'].dropna().unique().tolist())
selected_city = st.sidebar.selectbox("Select City", cities)

time_slots = ["All"] + sorted(data['Time_Slot'].dropna().unique().tolist())
selected_time_slot = st.sidebar.selectbox("Select Time Slot", time_slots)

statuses = ["All"] + sorted(data['Status'].dropna().unique().tolist())
selected_status = st.sidebar.selectbox("Select Status", statuses)

# Apply Filters
filtered_data = data.copy()
if selected_city != "All":
    filtered_data = filtered_data[filtered_data['City'] == selected_city]
if selected_time_slot != "All":
    filtered_data = filtered_data[filtered_data['Time_Slot'] == selected_time_slot]
if selected_status != "All":
    filtered_data = filtered_data[filtered_data['Status'] == selected_status]

# Key Performance Metrics
st.subheader("Key Metrics")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Orders", len(filtered_data))

with col2:
    avg_delivery = filtered_data['Delivery_Min'].mean()
    st.metric(
        "Average Delivery Time (Min)",
        f"{avg_delivery:.1f}" if not pd.isna(avg_delivery) else "N/A"
    )

with col3:
    total_revenue = filtered_data['Order_Amount'].sum()
    st.metric("Total Order Amount", f"{total_revenue:,.2f}")

st.divider()

# Visualizations
st.subheader("Visual Analysis")
sns.set_theme(style="whitegrid")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    fig1, ax1 = plt.subplots(figsize=(8, 4))
    sns.lineplot(
        data=filtered_data,
        x="Order_ID",
        y="Order_Amount",
        hue="Status",
        palette="Set2",
        ax=ax1
    )
    ax1.set_title("Order Amount Trend by Order ID")
    ax1.set_xlabel("Order ID")
    ax1.set_ylabel("Order Amount")
    st.pyplot(fig1)

with chart_col2:
    fig2, ax2 = plt.subplots(figsize=(8, 4))
    sns.barplot(
        data=filtered_data,
        x="City",
        y="Delivery_Min",
        hue="Status",
        palette="Set2",
        errorbar=None,
        ax=ax2
    )
    ax2.set_title("Average Delivery Time by City")
    ax2.set_xlabel("City")
    ax2.set_ylabel("Delivery Time (Minutes)")
    st.pyplot(fig2)

st.divider()

# Filtered Data Table
st.subheader("Order Dataset")
st.dataframe(filtered_data, use_container_width=True)
