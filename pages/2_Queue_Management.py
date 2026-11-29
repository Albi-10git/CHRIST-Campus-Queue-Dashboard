
import streamlit as st
from datetime import date

from database import (
    get_departments,
    get_tokens,
    update_token_status,
    get_admin_password
)


st.set_page_config(
    page_title="Queue Management",
    page_icon="📋",
    layout="wide"
)

st.title("📋 Administrator Queue Management")

st.write(
    "Manage student tokens and control the service queue."
)


# ADMIN LOGIN
password = st.text_input(
    "Admin Password",
    type="password"
)

if password == get_admin_password():

    st.success("Administrator access granted.")

    departments = get_departments()

    selected_department = st.selectbox(
        "Select Department",
        departments
    )

    tokens = get_tokens(
        selected_department,
        token_date=date.today()
    )

    st.subheader("Current Department Queue")

    if tokens.empty:

        st.info("No tokens have been registered today.")

    else:

        display_columns = [
            "token_no",
            "student_name",
            "register_no",
            "service",
            "created_at",
            "status"
        ]

        st.dataframe(
            tokens[display_columns],
            use_container_width=True,
            hide_index=True
        )

    # CALL NEXT TOKEN
    st.subheader("Call Next Student")

    waiting_tokens = tokens[
        tokens["status"] == "Waiting"
    ]

    if st.button("Call Next Token"):

        if waiting_tokens.empty:

            st.warning("There are no waiting students.")

        else:

            next_token = waiting_tokens.iloc[0]

            update_token_status(
                next_token["id"],
                "Serving"
            )

            st.success(
                f"Now serving {next_token['token_no']}"
            )

            st.rerun()

    # UPDATE STATUS
    st.subheader("Update Token Status")

    if not tokens.empty:

        token_options = dict(
            zip(tokens["token_no"], tokens["id"])
        )

        selected_token = st.selectbox(
            "Select Token",
            list(token_options.keys())
        )

        new_status = st.selectbox(
            "Select New Status",
            [
                "Waiting",
                "Serving",
                "Completed",
                "Cancelled"
            ]
        )

        if st.button("Update Token Status"):

            update_token_status(
                token_options[selected_token],
                new_status
            )

            st.success("Token status updated.")

            st.rerun()

    # QUICK STATUS SUMMARY
    st.subheader("Queue Summary")

    latest_tokens = get_tokens(
        selected_department,
        token_date=date.today()
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total",
        len(latest_tokens)
    )

    col2.metric(
        "Waiting",
        len(latest_tokens[latest_tokens["status"] == "Waiting"])
    )

    col3.metric(
        "Serving",
        len(latest_tokens[latest_tokens["status"] == "Serving"])
    )

    col4.metric(
        "Completed",
        len(latest_tokens[latest_tokens["status"] == "Completed"])
    )

elif password:

    st.error("Incorrect admin password.")

else:

    st.info("Enter the administrator password to manage queues.")
