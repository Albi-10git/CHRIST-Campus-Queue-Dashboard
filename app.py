
import streamlit as st
import matplotlib.pyplot as plt
from datetime import date

from database import get_tokens, get_departments


st.set_page_config(
    page_title="CHRIST Campus Queue Dashboard",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 CHRIST Campus Service Queue Dashboard")

st.write(
    "Monitor student queues and service performance "
    "across CHRIST University campus departments."
)

st.sidebar.title("CHRIST University")
st.sidebar.caption("Campus Service Management")
st.sidebar.info("Select a page from the navigation menu above.")


# Get today's token records
tokens = get_tokens(token_date=date.today())

if tokens.empty:
    waiting = 0
    serving = 0
    completed = 0
else:
    waiting = len(tokens[tokens["status"] == "Waiting"])
    serving = len(tokens[tokens["status"] == "Serving"])
    completed = len(tokens[tokens["status"] == "Completed"])


# KPI cards
col1, col2, col3, col4 = st.columns(4)

col1.metric("Today's Tokens", len(tokens))
col2.metric("Waiting", waiting)
col3.metric("Currently Serving", serving)
col4.metric("Completed", completed)


# Department-wise waiting chart
st.subheader("Department-wise Queue")

if not tokens.empty:

    waiting_data = tokens[
        tokens["status"] == "Waiting"
    ]

    if not waiting_data.empty:

        department_counts = (
            waiting_data.groupby("department").size()
        )

        fig, ax = plt.subplots(figsize=(10, 4))

        department_counts.plot(
            kind="bar",
            ax=ax
        )

        ax.set_title("Students Waiting by Department")
        ax.set_xlabel("Department")
        ax.set_ylabel("Number of Students")

        plt.xticks(rotation=25, ha="right")
        plt.tight_layout()

        st.pyplot(fig)
        plt.close(fig)

    else:
        st.info("There are currently no students waiting.")

else:
    st.info("No tokens have been registered today.")


# Recent token activity
st.subheader("Recent Token Activity")

all_tokens = get_tokens()

if not all_tokens.empty:

    recent = all_tokens.sort_values(
        "id",
        ascending=False
    ).head(10)

    # Hide private student details on the dashboard.
    public_columns = [
        "token_no",
        "department",
        "service",
        "created_at",
        "status"
    ]

    st.dataframe(
        recent[public_columns],
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No token activity is available yet.")


st.divider()

st.caption(
    "CHRIST Campus Service Queue & Waiting-Time Intelligence Dashboard"
)
