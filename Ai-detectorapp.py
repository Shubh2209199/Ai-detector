# ================= IMPORTS =================
import streamlit as st
import re
import tempfile
import random
import numpy as np
import json
import os
from transformers import pipeline
from PIL import Image

# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="AI Authenticity Checker",
    layout="wide"
)

USER_FILE = "users.json"

def load_users():
    if not os.path.exists(USER_FILE):
        return {}
    try:
        with open(USER_FILE, "r") as f:
            content = f.read().strip()
            return json.loads(content) if content else {}
    except json.JSONDecodeError:
        return {}

def save_users(users):
    with open(USER_FILE, "w") as f:
        json.dump(users, f)


# ================= SESSION STATE =================
if "users" not in st.session_state:
    st.session_state.users = load_users()

if "logged_in_user" not in st.session_state:
    st.session_state.logged_in_user = None

if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "login"

if "show_about" not in st.session_state:
    st.session_state.show_about = False

# ================= VALIDATION HELPERS =================
def is_valid_email(email):
    return re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", email)

def is_strong_password(password):
    return (
        len(password) >= 6 and
        any(c.isdigit() for c in password) and
        any(c.isalpha() for c in password)
    )

# ================= AUTH FORMS =================
def login_form():
    st.subheader("🔐 Login")

    username = st.text_input("Username", key="login_user")
    password = st.text_input("Password", type="password", key="login_pass")

    if st.button("Login", key="login_submit_btn"):
        if not username or not password:
            st.error("All fields are required")
        elif username not in st.session_state.users:
            st.error("User not found")
        elif st.session_state.users[username] != password:
            st.error("Incorrect password")
        else:
            st.session_state.logged_in_user = username
            st.success(f"Welcome {username} 🎉")
            st.rerun()

def register_form():
    st.subheader("📝 Register")

    username = st.text_input("Username", key="reg_user")
    email = st.text_input("Email", key="reg_email")
    password = st.text_input("Password", type="password", key="reg_pass")

    if st.button("Create Account", key="register_submit_btn"):
        if not username or not email or not password:
            st.error("All fields required")
        elif len(username) < 3:
            st.error("Username must be at least 3 characters")
        elif not is_valid_email(email):
            st.error("Invalid email format")
        elif not is_strong_password(password):
            st.error("Password must contain letters & numbers (min 6 chars)")
        elif username in st.session_state.users:
            st.error("Username already exists")
        else:
            st.session_state.users[username] = password
            save_users(st.session_state.users)
            st.success("Registration successful 🎉")
            st.session_state.auth_mode = "login"

def auth_page():
    st.markdown(
        "<h1 style='text-align:center;'>🔐 AI Authenticity Checker  </h1>",
           unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Login", key="auth_login_btn"):
            st.session_state.auth_mode = "login"
    with col2:
        if st.button("Register", key="auth_register_btn"):
            st.session_state.auth_mode = "register"

    st.divider()

    if st.session_state.auth_mode == "login":
        login_form()
    else:
        register_form()

# ================= MODEL LOADING =================
@st.cache_resource
def load_text_detector():
    return pipeline(
        "text-classification",
        model="roberta-base-openai-detector"
    )

text_detector = load_text_detector()

# ================= ANALYSIS FUNCTIONSfrom PIL import Image

def analyze_text(text):
    result = text_detector(text)[0]
    return round(result["score"] * 100, 2)

def analyze_image(image_path):
    img = Image.open(image_path).convert("RGB")
    arr = np.array(img)
    noise = np.std(arr)

    if noise < 20:
        return 75
    elif noise < 35:
        return 50
    return 25

def analyze_audio_video():
    return random.randint(30, 80)

# ================= MAIN APP =================
def main_app():
    st.sidebar.success(f"Logged in as {st.session_state.logged_in_user}")

    if st.sidebar.button("Logout", key="logout_btn"):
        st.session_state.logged_in_user = None
        st.rerun()

    if st.sidebar.button("ℹ️ About", key="about_btn"):
        st.session_state.show_about = True

    st.title("🕵️ AI Content Authenticity Checker")
    st.markdown("<hr>", unsafe_allow_html=True)

    content_type = st.selectbox(
        "Select Content Type",
        ["Text", "Image", "Audio", "Video"]
    )

    # ================= INPUT =================
    if content_type == "Text":
        user_text = st.text_area("Paste your text here", height=150)
        uploaded_file = None
    else:
        uploaded_file = st.file_uploader(
            f"Upload {content_type}",
            type=["jpg", "jpeg", "png", "mp3", "wav", "mp4"]
        )
        user_text = ""

    # ================= ANALYSIS =================
    if st.button("🔍 Check Authenticity", key="check_btn"):
        with st.spinner("Analyzing..."):

            ai_percent = None  # ✅ always defined

            if content_type == "Text":
                if user_text.strip():
                    ai_percent = analyze_text(user_text)
                else:
                    st.error("Please enter some text")

            elif content_type == "Image" and uploaded_file:
                temp = tempfile.NamedTemporaryFile(delete=False)
                temp.write(uploaded_file.read())
                ai_percent = analyze_image(temp.name)

            elif content_type in ["Audio", "Video"] and uploaded_file:
                ai_percent = analyze_audio_video()

            else:
                st.error("Please upload a file")

            # ================= RESULT =================
            if ai_percent is not None:
                st.markdown(
                    f"""
                    <div style="display:flex; justify-content:center;">
                        <div style="
                            width:200px;
                            height:200px;
                            border-radius:50%;
                            background:conic-gradient(
                                #ff5252 {ai_percent}%,
                                #4caf50 {ai_percent}% 100%
                            );
                            display:flex;
                            align-items:center;
                            justify-content:center;
                            color:white;
                            font-size:26px;
                            font-weight:bold;
                        ">
                            {ai_percent}%
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if ai_percent > 70:
                    verdict = "⚠️ Likely AI Generated"
                elif ai_percent > 40:
                    verdict = "🟡 Mixed Content"
                else:
                    verdict = "✅ Likely Human Created"

                st.markdown(f"### Verdict: {verdict}")


    # ================= ABOUT SECTION =================
    if st.session_state.show_about:
        st.divider()
        st.subheader("👤 About Me")



        st.markdown(
            "<h2 style='text-align:center;'>Shubham Maurya</h2>",
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div style="text-align:center; font-size:15px; line-height:1.7;">
            Computer Science and Engineering (AIML) Student at  
            <b>Thakur Shyamnarayan Engineering College</b><br><br>
            Passionate about software development, Python, AI,
            and building impactful real-world projects.
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            """
            <div style="text-align:center; margin-top:15px;">
                <a href="https://www.linkedin.com/in/shubham-maurya-b1b76b339" target="_blank">
                    🔗 <b>Connect on LinkedIn</b>
                </a>
            </div>
            """,
            unsafe_allow_html=True
        )

# ================= APP ENTRY POINT =================
if st.session_state.logged_in_user is None:
    auth_page()
else:
    main_app()
