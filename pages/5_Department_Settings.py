
import streamlit as st

from database import (
    get_admin_password,
    get_departments,
    get_all_counters,
    get_connection
)


st.set_page_config(
    page_title="Department Settings",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ Department & Counter Settings")

st.write(
    "Manage campus departments and service counters."
)

password = st.text_input(
    "Admin Password",
    type="password"
)

if password == get_admin_password():

    st.success("Administrator access granted.")

    # ADD DEPARTMENT
    st.subheader("1. Add Department")

    new_department = st.text_input(
        "Department Name",
        key="new_department"
    )

    if st.button("Add Department"):

        if not new_department.strip():

            st.warning("Please enter a department name.")

        else:

            conn = get_connection()

            try:

                conn.execute(
                    """
                    INSERT INTO departments (department_name)
                    VALUES (?)
                    """,
                    (new_department.strip(),)
                )

                conn.commit()

                st.success("Department added successfully.")

            except Exception:

                st.error(
                    "Department already exists or could not be added."
                )

            finally:

                conn.close()

    # VIEW DEPARTMENTS
    st.subheader("2. Existing Departments")

    departments = get_departments()

    st.dataframe(
        {"Department Name": departments},
        use_container_width=True,
        hide_index=True
    )

    # ADD COUNTER
    st.subheader("3. Add Service Counter")

    if departments:

        selected_department = st.selectbox(
            "Select Department",
            departments,
            key="new_counter_department"
        )

        counter_name = st.text_input(
            "Counter Name"
        )

        if st.button("Add Counter"):

            if not counter_name.strip():

                st.warning("Please enter a counter name.")

            else:

                conn = get_connection()

                conn.execute(
                    """
                    INSERT INTO counters
                    (department, counter_name, active)
                    VALUES (?, ?, 1)
                    """,
                    (
                        selected_department,
                        counter_name.strip()
                    )
                )

                conn.commit()
                conn.close()

                st.success("Counter added successfully.")

                st.rerun()

    # VIEW COUNTERS
    st.subheader("4. Existing Counters")

    counters = get_all_counters()

    if counters.empty:

        st.info("No counters are available.")

    else:

        display_counters = counters.copy()

        display_counters["Status"] = display_counters[
            "active"
        ].map({
            1: "Active",
            0: "Inactive"
        })

        st.dataframe(
            display_counters[
                ["id", "department", "counter_name", "Status"]
            ],
            use_container_width=True,
            hide_index=True
        )

        # UPDATE COUNTER
        st.subheader("5. Activate or Deactivate Counter")

        selected_counter = st.selectbox(
            "Select Counter ID",
            counters["id"].tolist()
        )

        selected_row = counters[
            counters["id"] == selected_counter
        ].iloc[0]

        current_status = (
            "Active"
            if selected_row["active"] == 1
            else "Inactive"
        )

        new_status = st.selectbox(
            "New Counter Status",
            ["Active", "Inactive"],
            index=0 if current_status == "Active" else 1
        )

        if st.button("Update Counter Status"):

            conn = get_connection()

            conn.execute(
                """
                UPDATE counters
                SET active = ?
                WHERE id = ?
                """,
                (
                    1 if new_status == "Active" else 0,
                    int(selected_counter)
                )
            )

            conn.commit()
            conn.close()

            st.success("Counter status updated.")

            st.rerun()

elif password:

    st.error("Incorrect admin password.")

else:

    st.info("Enter the administrator password to manage settings.")
