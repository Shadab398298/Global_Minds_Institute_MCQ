
import streamlit as st
import hashlib
import hmac


def verify_author_password(password):
    """Verify Author password using PBKDF2 hash."""

    try:
        stored_hash = st.secrets["AUTHOR_PASSWORD_HASH"]

        salt, expected_hash = stored_hash.split(":", 1)

        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600000
        ).hex()

        return hmac.compare_digest(actual_hash, expected_hash)

    except (KeyError, ValueError):
        return False


def author_login():
    """Show Author login and return login status."""

    if st.session_state.get("author_logged_in", False):
        st.success("Author Access Active")
        if st.button("Author Logout"):
            st.session_state.author_logged_in = False
            st.rerun()
        return True

    with st.form("author_login_form"):
        st.subheader("🔐 Author Access")
        password = st.text_input(
            "Enter Author Password",
            type="password"
        )
        submitted = st.form_submit_button("Login")

        if submitted:
            if verify_author_password(password):
                st.session_state.author_logged_in = True
                st.success("Author Login Successful")
                st.rerun()
            else:
                st.error("Incorrect Author Password")

    return False
