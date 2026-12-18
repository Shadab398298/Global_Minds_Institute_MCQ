# Author Login और Global Access Control के लिए जरूरी modules
import streamlit as st
import hashlib
import hmac

# Database से Global Status बदलने और पढ़ने वाले functions import करें
from utils.database import set_author_access, get_author_access


# यह function Author के password को सुरक्षित तरीके से verify करता है।
def verify_author_password(password):

    try:
        # Secrets में सेव Author Password Hash प्राप्त करें
        stored_hash = st.secrets["AUTHOR_PASSWORD_HASH"]

        # Salt और Expected Hash अलग करें
        salt, expected_hash = stored_hash.split(":", 1)

        # Enter किए गए password का hash तैयार करें
        actual_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt.encode("utf-8"),
            600000
        ).hex()

        # दोनों hashes को सुरक्षित तरीके से compare करें
        return hmac.compare_digest(actual_hash, expected_hash)

    except (KeyError, ValueError):
        # Secret उपलब्ध न होने या गलत format होने पर Login असफल होगा
        return False


# यह function Author Login/Logout और पूरी वेबसाइट का Global Lock नियंत्रित करता है।
def author_login():

    # यह पहचानता है कि वर्तमान browser session में Author ने Login किया है।
    is_author = st.session_state.get("author_logged_in", False)

    # Database से पूरी वेबसाइट का वर्तमान Global Status प्राप्त करें
    global_status = get_author_access()

    # यदि इसी browser में Author Login है तो Logout का विकल्प दिखाएँ
    if is_author:

        st.success("Author Access Active — Website Unlocked")

        # Author Logout करने पर पूरी वेबसाइट LOCKED हो जाएगी
        if st.button("Author Logout"):

            set_author_access("LOCKED")
            st.session_state.author_logged_in = False

            st.success("Website Locked Successfully")
            st.rerun()

        return global_status == "UNLOCKED"

    # यदि Author पहले से Login नहीं है, लेकिन Global Status UNLOCKED है
    # तो सभी visitors को MCQ देखने की अनुमति मिलेगी।
    if global_status == "UNLOCKED":

        st.success("MCQ Access Unlocked")
        return True

    # Global Status LOCKED होने पर Author Login Form दिखाएँ
    with st.form("author_login_form"):

        st.subheader("🔐 Author Access")

        # Author से Password प्राप्त करें
        password = st.text_input(
            "Enter Author Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

        # Login button दबाने पर Password verify करें
        if submitted:

            if verify_author_password(password):

                # वर्तमान browser session को Author session के रूप में पहचानें
                st.session_state.author_logged_in = True

                # Database में पूरी वेबसाइट का Global Status UNLOCKED करें
                set_author_access("UNLOCKED")

                st.success("Author Login Successful")
                st.rerun()

            else:
                # गलत Password होने पर Error दिखाएँ
                st.error("Incorrect Author Password")

    # Global Status LOCKED होने पर MCQ बंद रहेंगे
    return False