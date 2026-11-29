
import streamlit as st
import pandas as pd
from datetime import date

from database import (
    get_departments,
    get_tokens,
    create_token,
    get_token_by_number,
    get_active_counters,
    get_average_service_time
)


st.set_page_config(
    page_title="Student Portal",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Service Portal")

st.write(
    "Register for campus services, track your token "
    "and view the department-wise live queue."
)

departments = get_departments()

tab1, tab2, tab3 = st.tabs([
    "Register Token",
    "Track Token",
    "Live Queue"
])


# =====================================================
# TAB 1: REGISTER TOKEN
# =====================================================


with tab1:

    st.subheader("Register for a Campus Service")

    department_services = {
        "Examination Office": [
            "Exam Registration",
            "Hall Ticket",
            "Results Enquiry"
        ],
        "Accounts Office": [
            "Fee Payment",
            "Fee Receipt",
            "Scholarship Enquiry"
        ],
        "Administration Office": [
            "Bonafide Certificate",
            "ID Card",
            "General Enquiry"
        ],
        "Library Helpdesk": [
            "Book Issue",
            "Book Return",
            "Library Account"
        ],
        "IT Support": [
            "Wi-Fi Support",
            "Portal Support",
            "Technical Help"
        ]
    }

    # Keep department and service dropdowns OUTSIDE the form.
    # This allows Streamlit to update services immediately.

    department = st.selectbox(
        "Select Department",
        departments,
        key="registration_department"
    )

    service_options = department_services.get(
        department,
        ["General Enquiry"]
    )

    service = st.selectbox(
        "Select Service",
        service_options,
        key=f"registration_service_{department}"
    )

    # Student details and submit button remain inside the form.
    with st.form("student_registration"):

        student_name = st.text_input("Student Name")

        register_no = st.text_input("Register Number")

        submitted = st.form_submit_button(
            "Generate Token"
        )

        if submitted:

            if not student_name.strip() or not register_no.strip():

                st.error(
                    "Please enter your name and register number."
                )

            else:

                token_number = create_token(
                    student_name,
                    register_no,
                    department,
                    service
                )

                st.success(
                    f"Your token number is {token_number}"
                )

                st.info(
                    "Save your token number to track your queue."
                )

# =====================================================
# TAB 2: TRACK TOKEN
# =====================================================

with tab2:

    st.subheader("Track Your Token")

    search_token = st.text_input(
        "Enter your token number",
        key="track_token_input"
    )

    if st.button("Track Token", key="track_button"):

        if not search_token.strip():

            st.warning("Please enter a token number.")

        else:

            result = get_token_by_number(search_token)

            if result.empty:

                st.error("Token not found.")

            else:

                token = result.iloc[0]

                st.success(
                    f"Token: {token['token_no']}"
                )

                st.write("Department:", token["department"])
                st.write("Service:", token["service"])
                st.write("Status:", token["status"])

                if token["status"] == "Waiting":

                    department_tokens = get_tokens(
                        token["department"],
                        token_date=date.today()
                    )

                    ahead = department_tokens[
                        (department_tokens["status"] == "Waiting")
                        & (department_tokens["id"] < token["id"])
                    ].shape[0]

                    counters = get_active_counters(
                        token["department"]
                    )

                    service_time = get_average_service_time(
                        token["department"]
                    )

                    if counters > 0:

                        estimate = round(
                            (ahead + 1) * service_time / counters
                        )

                        st.metric(
                            "Estimated Waiting Time",
                            f"{estimate} minutes"
                        )

                        st.write(
                            f"Students ahead of you: {ahead}"
                        )

                    else:

                        st.warning(
                            "No active counters are available."
                        )

                elif token["status"] == "Serving":

                    st.info(
                        "Your token is currently being served."
                    )

                elif token["status"] == "Completed":

                    st.success(
                        "Your service has been completed."
                    )

                elif token["status"] == "Cancelled":

                    st.warning(
                        "This token has been cancelled."
                    )


# =====================================================
# TAB 3: PUBLIC LIVE QUEUE
# =====================================================

with tab3:

    st.subheader("Department-wise Live Queue")

    st.write(
        "View currently serving and waiting token numbers. "
        "Student names and register numbers are not displayed."
    )

    selected_department = st.selectbox(
        "Select Department",
        departments,
        key="live_queue_department"
    )

    if st.button("Refresh Live Queue"):

        st.rerun()

    live_tokens = get_tokens(
        selected_department,
        token_date=date.today()
    )

    if live_tokens.empty:

        st.info(
            "No tokens have been registered in this department today."
        )

    else:

        serving_tokens = live_tokens[
            live_tokens["status"] == "Serving"
        ]

        waiting_tokens = live_tokens[
            live_tokens["status"] == "Waiting"
        ]

        completed_tokens = live_tokens[
            live_tokens["status"] == "Completed"
        ]

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Currently Serving",
            len(serving_tokens)
        )

        col2.metric(
            "Waiting",
            len(waiting_tokens)
        )

        col3.metric(
            "Completed",
            len(completed_tokens)
        )

        st.divider()

        st.subheader("Now Serving")

        if serving_tokens.empty:

            st.info("No token is currently being served.")

        else:

            for _, row in serving_tokens.iterrows():

                st.success(
                    f"Now Serving: {row['token_no']}"
                )

        st.subheader("Waiting Queue")

        if waiting_tokens.empty:

            st.info("No students are currently waiting.")

        else:

            public_waiting = waiting_tokens[
                [
                    "token_no",
                    "service",
                    "status"
                ]
            ].copy()

            public_waiting.insert(
                0,
                "Queue Position",
                range(1, len(public_waiting) + 1)
            )

            st.dataframe(
                public_waiting,
                use_container_width=True,
                hide_index=True
            )

        st.caption(
            "Queue information is based on the latest database records. "
            "Click Refresh Live Queue to reload the display."
        )
