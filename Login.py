import streamlit as st

st.set_page_config(page_title="Login", layout="centered")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

st.title("🔐 Stock Market Application Login")

username = st.text_input("Username")
password = st.text_input("Password", type="password")

# Demo credentials (change if you want)
VALID_USER = "admin"
VALID_PASS = "admin123"

if st.button("Login"):
    if username == VALID_USER and password == VALID_PASS:
        st.session_state.logged_in = True
        st.success("Login Successful ✅")
        st.rerun()
    else:
        st.error("Invalid username or password ❌")
