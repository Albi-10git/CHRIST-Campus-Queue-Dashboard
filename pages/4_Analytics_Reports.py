
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from database import get_historical_data


st.set_page_config(
    page_title="Analytics and Reports",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Analytics & Reports")

st.write(
    "Analyze historical campus service activity "
    "using data processing and visualization."
)

history = get_historical_data()

history["service_date"] = pd.to_datetime(
    history["service_date"]
)

history["arrival_time"] = pd.to_datetime(
    history["arrival_time"]
)


# KPI METRICS
col1, col2, col3 = st.columns(3)

col1.metric(
    "Historical Records",
    len(history)
)

col2.metric(
    "Average Waiting Time",
    f"{history['waiting_time'].mean():.1f} min"
)

col3.metric(
    "Average Service Duration",
    f"{history['service_duration'].mean():.1f} min"
)


# DEPARTMENT-WISE WAITING TIME
st.subheader("1. Average Waiting Time by Department")

average_wait = history.groupby(
    "department"
)["waiting_time"].mean()

fig, ax = plt.subplots(figsize=(10, 4))

average_wait.plot(
    kind="bar",
    ax=ax
)

ax.set_title("Average Waiting Time by Department")
ax.set_xlabel("Department")
ax.set_ylabel("Waiting Time (Minutes)")

plt.xticks(rotation=25, ha="right")
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# WAITING TIME DISTRIBUTION
st.subheader("2. Waiting Time Distribution")

fig, ax = plt.subplots(figsize=(10, 4))

ax.hist(
    history["waiting_time"],
    bins=15,
    edgecolor="black"
)

ax.set_title("Distribution of Student Waiting Times")
ax.set_xlabel("Waiting Time (Minutes)")
ax.set_ylabel("Number of Records")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# DAILY TOKEN TREND
st.subheader("3. Daily Token Trend")

daily_tokens = history.groupby(
    "service_date"
).size()

fig, ax = plt.subplots(figsize=(10, 4))

daily_tokens.plot(
    kind="line",
    marker="o",
    ax=ax
)

ax.set_title("Daily Campus Service Usage")
ax.set_xlabel("Date")
ax.set_ylabel("Number of Tokens")

plt.xticks(rotation=30)
plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# PEAK ARRIVAL HOURS
st.subheader("4. Peak Student Arrival Hours")

history["arrival_hour"] = history[
    "arrival_time"
].dt.hour

peak_hours = history.groupby(
    "arrival_hour"
).size()

fig, ax = plt.subplots(figsize=(10, 4))

peak_hours.plot(
    kind="bar",
    ax=ax
)

ax.set_title("Peak Student Arrival Hours")
ax.set_xlabel("Arrival Hour")
ax.set_ylabel("Number of Students")

plt.tight_layout()

st.pyplot(fig)
plt.close(fig)


# DEPARTMENT FILTER
st.subheader("5. Department-wise Data")

selected_department = st.selectbox(
    "Select Department",
    ["All Departments"] + sorted(
        history["department"].unique().tolist()
    )
)

if selected_department == "All Departments":

    filtered_data = history

else:

    filtered_data = history[
        history["department"] == selected_department
    ]

st.dataframe(
    filtered_data.head(50),
    use_container_width=True,
    hide_index=True
)

# DATASET DOWNLOAD
st.subheader("6. Download Historical Dataset")

st.download_button(
    label="Download CSV Dataset",
    data=history.to_csv(index=False),
    file_name="campus_queue_dataset.csv",
    mime="text/csv"
)

st.caption(
    "The historical records are simulated demonstration data, "
    "not actual CHRIST University service records."
)
