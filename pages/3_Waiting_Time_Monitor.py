
import streamlit as st

from database import (
    get_departments,
    get_tokens,
    get_active_counters,
    get_average_service_time
)


st.set_page_config(
    page_title="Waiting Time Monitor",
    page_icon="⏱️",
    layout="wide"
)

st.title("⏱️ Waiting-Time Monitor")

st.write(
    "Monitor waiting students, active service counters "
    "and estimated waiting times across departments."
)

departments = get_departments()

for department in departments:

    tokens = get_tokens(department)

    waiting_tokens = tokens[
        tokens["status"] == "Waiting"
    ]

    serving_tokens = tokens[
        tokens["status"] == "Serving"
    ]

    active_counters = get_active_counters(department)

    average_service = get_average_service_time(
        department
    )

    if active_counters > 0:

        estimated_wait = round(
            len(waiting_tokens) * average_service / active_counters
        )

    else:

        estimated_wait = 0

    with st.expander(department, expanded=True):

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Students Waiting",
            len(waiting_tokens)
        )

        col2.metric(
            "Currently Serving",
            len(serving_tokens)
        )

        col3.metric(
            "Active Counters",
            active_counters
        )

        col4.metric(
            "Estimated Waiting Time",
            f"{estimated_wait} min"
        )

        if active_counters == 0:

            st.warning(
                "No active counters are available."
            )

        elif len(waiting_tokens) == 0:

            st.success(
                "There are no students waiting in this department."
            )

st.divider()

st.caption(
    "Waiting times are approximate estimates based on historical "
    "average service duration and active counters. Actual waiting "
    "times may vary."
)
