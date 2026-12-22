import streamlit as st


pages = [
    st.Page(
        "pages/00_Commercial_Overview.py",
        title="Commercial Overview",
        default=True,
    ),
    st.Page(
        "pages/01_Customer_Intelligence.py",
        title="Customer Intelligence",
        url_path="Customer_Intelligence",
    ),
    st.Page(
        "pages/02_Distribution_Economics.py",
        title="Distribution Economics",
        url_path="Distribution_Economics",
    ),
    st.Page(
        "pages/03_Network_Economics.py",
        title="Network Economics",
        url_path="Network_Economics",
    ),
]

navigation = st.navigation(pages)

navigation.run()
