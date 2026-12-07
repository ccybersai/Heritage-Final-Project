import streamlit as st
import pandas as pd
from datetime import date
import database as db


# PAGE CONFIGURATION

st.set_page_config (
page_title = "Community Heritage Collections Dashboard",
page_icon = "📚",
layout = "wide"
)

st.title ("Community Heritage Collections Dashboard")

st.caption (
"A Streamlit frontend application built to display "
"data from our normalized relational schema."
)

if "message" in st.session_state:
st.success (st.session_state.pop ("message"))


# RETRIEVE DATABASE RECORDS

data = db.return_all_items ()
categories = db.category_count ()
contributors = db.return_contributors ()

total = len (data)

category_options = data["Category"].dropna ().unique ().tolist ()

# Ensure all three categories are available
for singular, plural in [
("Photograph", "Photographs"),
("Artifact", "Artifacts"),
("Oral History", "Oral Histories")
]:
if not any (
    c.lower ().strip () in (singular.lower (), plural.lower ())
    for c in category_options
):
    category_options.append (singular)

contributor_ids = contributors["Contributor_ID"].tolist ()

contributor_names = dict (zip (
contributors["Contributor_ID"],
contributors["Name"]
))


# DASHBOARD METRICS

st.metric ("Total Collection", total)

st.subheader ("Collection Analytics")

st.dataframe (categories, hide_index = True)

st.bar_chart (
categories,
x = "Category",
y = "Category_Count"
)


# NAVIGATION

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs ([
"Full Collection",
"Contributor Analytics",
"Date Range",
"Add Item",
"Update / Delete",
"Add Contributor"
])


# TAB 1: FULL COLLECTION AND SEARCH

with tab1:

st.subheader ("Full Collection")

search = st.text_input ("Search collection")

filtered = data.copy ()

if search:
    filtered = filtered [
        filtered.astype (str).apply (
            lambda column: column.str.contains (
                search, case = False, regex = False
            )
        ).any (axis = 1)
    ]

st.metric ("Matching Items", len (filtered))

st.dataframe (filtered, hide_index = True)


# TAB 2: CONTRIBUTOR ANALYTICS

with tab2:

st.subheader ("Contributor Analytics")

contributions = db.contributor_count ()

st.metric ("Total Contributors", len (contributors))

st.dataframe (contributions, hide_index = True)

if contributor_ids:

    selected = st.selectbox (
        "Select Contributor",
        contributor_ids,
        format_func = lambda x: contributor_names[x]
    )

    results = contributions [
        contributions["Contributor_ID"] == selected
    ]

    st.metric (
        "Total Contributions",
        int (results["Total_Contributions"].sum ())
    )

    st.dataframe (results, hide_index = True)

    st.bar_chart (
        results[
            ["Photographs", "Artifacts", "Oral_Histories"]
        ].sum ()
    )


# TAB 3: DATE RANGE ANALYTICS

with tab3:

st.subheader ("Contributions by Date Range")

dates = pd.to_datetime (
    data["Date_Contributed"],
    errors = "coerce",
    format = "mixed"
).dropna ().dt.date

if not dates.empty:

    minimum = dates.min ()
    maximum = dates.max ()

    if minimum != maximum:

        start_date, end_date = st.slider (
            "Select Contribution Date Range",
            min_value = minimum,
            max_value = maximum,
            value = (minimum, maximum)
        )

    else:
        start_date = minimum
        end_date = maximum
        st.write ("Contribution date:", minimum)

    items = db.items_by_date (
        str (start_date), str (end_date)
    )

    date_categories = db.categories_by_date (
        str (start_date), str (end_date)
    )

    st.metric ("Items Contributed", len (items))

    st.dataframe (items, hide_index = True)

    st.subheader ("Category Distribution")

    st.dataframe (date_categories, hide_index = True)

    st.bar_chart (
        date_categories,
        x = "Category",
        y = "Category_Count"
    )

else:
    st.info ("No valid contribution dates found.")


# REUSABLE FORM FUNCTIONS

def display_value (record, column, default = ""):
value = record.get (column, default)

if pd.isna (value):
    return default

return str (value)


def subtype_fields (category, record, key):

table = db.category_type (category)

if table == "PHOTOGRAPH":
    return {
        "Photo_Type": st.text_input (
            "Photo Type",
            value = display_value (record, "Photo_Type"),
            key = key + "_photo"
        )
    }

elif table == "ARTIFACT":
    return {
        "Artifact_Type": st.text_input (
            "Artifact Type",
            value = display_value (record, "Artifact_Type"),
            key = key + "_artifact"
        ),
        "Material": st.text_input (
            "Material",
            value = display_value (record, "Material"),
            key = key + "_material"
        )
    }

elif table == "ORAL_HISTORY":
    return {
        "Medium": st.text_input (
            "Medium",
            value = display_value (record, "Medium"),
            key = key + "_medium"
        ),
        "Duration": st.text_input (
            "Duration",
            value = display_value (record, "Duration"),
            key = key + "_duration"
        )
    }


# TAB 4: CREATE ITEM

with tab4:

st.subheader ("Add Item to Collection")

category = st.selectbox (
    "Select Category",
    category_options,
    key = "add_category"
)

if not contributor_ids:
    st.warning ("Add a contributor before adding an item.")

else:

    with st.form ("add_item", clear_on_submit = True):

        description = st.text_input ("Description")

        item_date = st.text_input (
            "Item Date (YYYY-MM-DD)"
        )

        item_location = st.text_input ("Item Location")

        contributor_id = st.selectbox (
            "Contributor",
            contributor_ids,
            format_func = lambda x: contributor_names[x]
        )

        date_contributed = st.date_input (
            "Date Contributed",
            value = date.today ()
        )

        details = subtype_fields (category, {}, "add")

        submitted = st.form_submit_button ("Add Item")

        if submitted:

            if not description.strip ():
                st.error ("Description is required.")

            else:

                try:
                    item_id = db.add_item (
                        description,
                        category,
                        item_date,
                        item_location,
                        contributor_id,
                        str (date_contributed),
                        details
                    )

                    st.session_state["message"] = (
                        f"Item {item_id} successfully added."
                    )

                    st.rerun ()

                except Exception as error:
                    st.error (str (error))


# TAB 5: UPDATE AND DELETE

with tab5:

st.subheader ("Manage Collection")

if data.empty:
    st.info ("No items available.")

else:

    item_id = st.selectbox (
        "Select Item ID",
        data["Item_ID"].tolist ()
    )

    current = data [
        data["Item_ID"] == item_id
    ].iloc[0]

    current_category = current["Category"]

    st.write ("Selected Item:", current["Description"])

    edit_category = st.selectbox (
        "Category",
        category_options,
        index = category_options.index (current_category),
        key = f"edit_category_{item_id}"
    )

    subtype = db.return_subtype (
        item_id, current_category
    )

    if (
        not subtype.empty
        and db.category_type (edit_category)
        == db.category_type (current_category)
    ):
        subtype_record = subtype.iloc[0]

    else:
        subtype_record = {}

    st.subheader ("Update Item")

    if contributor_ids:

        current_contributor = current["Contributor_ID"]

        contributor_index = (
            contributor_ids.index (current_contributor)
            if current_contributor in contributor_ids
            else 0
        )

        with st.form (f"update_item_{item_id}"):

            new_description = st.text_input (
                "Description",
                value = display_value (current, "Description")
            )

            new_date = st.text_input (
                "Item Date",
                value = display_value (current, "Item_Date")
            )

            new_location = st.text_input (
                "Item Location",
                value = display_value (current, "Item_Location")
            )

            new_contributor = st.selectbox (
                "Contributor",
                contributor_ids,
                index = contributor_index,
                format_func = lambda x: contributor_names[x]
            )

            new_contribution_date = st.text_input (
                "Date Contributed (YYYY-MM-DD)",
                value = display_value (
                    current, "Date_Contributed"
                )
            )

            new_details = subtype_fields (
                edit_category,
                subtype_record,
                f"edit_{item_id}_{edit_category}"
            )

            updated = st.form_submit_button ("Save Changes")

            if updated:

                if not new_description.strip ():
                    st.error ("Description is required.")

                else:

                    try:
                        db.update_item (
                            item_id,
                            new_description,
                            edit_category,
                            new_date,
                            new_location,
                            new_contributor,
                            new_contribution_date,
                            new_details
                        )

                        st.session_state["message"] = (
                            "Item successfully updated."
                        )

                        st.rerun ()

                    except Exception as error:
                        st.error (str (error))

    st.divider ()

    st.subheader ("Delete Item")

    st.warning ("Deletion permanently removes the selected item.")

    password = st.text_input (
        "Administrator Password",
        type = "password"
    )

    confirmed = st.checkbox (
        "I confirm that I want to delete this item."
    )

    if st.button ("Delete Item", disabled = not confirmed):

        try:
            db.delete_item (item_id, password)

            st.session_state["message"] = (
                "Item successfully deleted."
            )

            st.rerun ()

        except Exception as error:
            st.error (str (error))


# TAB 6: CREATE CONTRIBUTOR

with tab6:

st.subheader ("Register New Contributor")

with st.form ("add_contributor", clear_on_submit = True):

    name = st.text_input ("Name")
    email = st.text_input ("Email")
    address = st.text_input ("Address")
    phone = st.text_input ("Phone")

    submitted = st.form_submit_button ("Add Contributor")

    if submitted:

        if not name.strip ():
            st.error ("Name is required.")

        else:

            try:
                contributor_id = db.add_contributor (
                    name, email, address, phone
                )

                st.session_state["message"] = (
                    f"Contributor {contributor_id} successfully added."
                )

                st.rerun ()

            except Exception as error:
                st.error (str (error))

st.subheader ("Registered Contributors")

st.dataframe (contributors, hide_index = True)