
import streamlit as st
import pandas as pd
from datetime import date

from donors import register_donor, get_donors

from inventory import (
    add_blood_unit,
    get_blood_units,
    get_available_units_count
)

st.set_page_config(
    page_title="Blood Bank Registry",
    page_icon="🩸",
    layout="wide"
)

st.title("🩸 Blood Bank Stock & Donor Registry")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Dashboard", "Donor Registration", "Blood Inventory"]
)


# ---------------- DASHBOARD ----------------

if menu == "Dashboard":

    st.header("System Overview")
    st.success("Database connected successfully!")

    donors = get_donors()
    available_units = get_available_units_count()

    col1, col2, col3 = st.columns(3)

    col1.metric("Registered Donors", len(donors))
    col2.metric("Available Units", available_units)
    col3.metric("Pending Requests", 0)


# ---------------- DONOR REGISTRATION ----------------

elif menu == "Donor Registration":

    st.header("Register New Donor")

    with st.form("donor_form"):

        name = st.text_input("Full Name")

        age = st.number_input(
            "Age",
            min_value=0,
            max_value=120,
            step=1
        )

        blood_group = st.selectbox(
            "Blood Group",
            ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        )

        phone = st.text_input("Phone Number")

        consent = st.checkbox(
            "I confirm that consent has been obtained."
        )

        submit = st.form_submit_button("Register Donor")

        if submit:

            if not name.strip():
                st.error("Please enter donor name.")

            elif age < 18:
                st.error("Donor must meet the applicable minimum age requirement.")

            elif not phone.isdigit() or len(phone) != 10:
                st.error("Enter a valid 10-digit phone number.")

            elif not consent:
                st.error("Consent confirmation is required.")

            else:

                register_donor(
                    name.strip(),
                    int(age),
                    blood_group,
                    phone,
                    consent
                )

                st.success("Donor registered successfully!")
                st.rerun()

    st.subheader("Registered Donors")

    donors = get_donors()

    if donors:

        df = pd.DataFrame(
            donors,
            columns=[
                "Donor ID",
                "Name",
                "Age",
                "Blood Group",
                "Phone",
                "Consent"
            ]
        )

        st.dataframe(df, use_container_width=True)

    else:
        st.info("No donors registered yet.")


# ---------------- BLOOD INVENTORY ----------------

elif menu == "Blood Inventory":

    st.header("🩸 Blood Inventory Management")

    donors = get_donors()

    if not donors:

        st.warning("Register a donor before adding a blood unit.")

    else:

        donor_options = {
            f"{donor[1]} (ID: {donor[0]})": donor[0]
            for donor in donors
        }

        st.subheader("Add New Blood Unit")

        with st.form("inventory_form"):

            selected_donor = st.selectbox(
                "Select Donor",
                list(donor_options.keys())
            )

            component = st.selectbox(
                "Blood Component",
                [
                    "Whole Blood",
                    "Red Blood Cells",
                    "Plasma",
                    "Platelets"
                ]
            )

            blood_group = st.selectbox(
                "Blood Group",
                ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
            )

            collection_date = st.date_input(
                "Collection Date",
                value=date.today()
            )

            expiry_date = st.date_input(
                "Expiry Date"
            )

            submit_unit = st.form_submit_button(
                "Add Blood Unit"
            )

            if submit_unit:

                if expiry_date <= collection_date:
                    st.error("Expiry date must be after collection date.")

                elif collection_date > date.today():
                    st.error("Collection date cannot be in the future.")

                else:

                    try:
                        add_blood_unit(
                            donor_options[selected_donor],
                            component,
                            blood_group,
                            collection_date,
                            expiry_date
                        )

                        st.success("Blood unit added successfully!")
                        st.rerun()

                    except Exception as e:
                        st.error(f"Could not add blood unit: {e}")

    st.divider()

    st.subheader("Current Blood Stock")

    units = get_blood_units()

    if units:

        df = pd.DataFrame(
            units,
            columns=[
                "Unit ID",
                "Donor Name",
                "Component",
                "Blood Group",
                "Collection Date",
                "Expiry Date",
                "Status"
            ]
        )

        df["Expiry Date"] = pd.to_datetime(df["Expiry Date"])

        df["Stock Status"] = df.apply(
            lambda row: (
                "Expired"
                if row["Expiry Date"].date() < date.today()
                else row["Status"]
            ),
            axis=1
        )

        selected_group = st.selectbox(
            "Filter by Blood Group",
            ["All"] + ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]
        )

        if selected_group != "All":
            df = df[df["Blood Group"] == selected_group]

        st.dataframe(df, use_container_width=True)

    else:

        st.info("No blood units added yet.")
