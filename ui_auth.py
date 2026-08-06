import streamlit as st
from auth.auth import sign_in, sign_up
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

def auth_page():

    st.title("🔐 Welcome to ExamCraft AI")

    option = st.radio(
        "Choose",
        ["Login", "Sign Up"],
        horizontal=True,
    )

    email = st.text_input("Email")

    password = st.text_input(
        "Password",
        type="password",
    )

    if st.button(option):

        try:

            if option == "Login":
                user = sign_in(email, password)
                st.session_state.logged_in = True
                st.session_state.user = email
                st.success("Login Successful ✅")
                st.rerun()
            else:

                sign_up(email, password)

                st.success("Account Created Successfully 🎉")

        except Exception as e:

            st.error(str(e))