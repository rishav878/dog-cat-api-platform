import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="Dog-Cat API Platform",
    page_icon="🐾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Helpers ──────────────────────────────────────────────────────────

def api_get(endpoint, token):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", headers={"Authorization": f"Bearer {token}"}, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def api_post(endpoint, data, token=None, files=None):
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        if files:
            r = requests.post(f"{API_BASE}{endpoint}", headers=headers, files=files, timeout=30)
        else:
            r = requests.post(f"{API_BASE}{endpoint}", headers=headers, json=data, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def api_delete(endpoint, token):
    try:
        r = requests.delete(f"{API_BASE}{endpoint}", headers={"Authorization": f"Bearer {token}"}, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def is_logged_in():
    return "token" in st.session_state and st.session_state.token

def logout():
    for k in ["token", "user", "page"]:
        st.session_state.pop(k, None)
    st.rerun()

# ── CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 1.2rem; border-radius: 12px; color: white;
    text-align: center; margin-bottom: 1rem;
}
.metric-value { font-size: 2rem; font-weight: bold; }
.metric-label { font-size: 0.85rem; opacity: 0.85; }
.api-key-box {
    background: #1a1a2e; color: #00ff88; padding: 1rem;
    border-radius: 8px; font-family: monospace; font-size: 0.9rem;
    word-break: break-all; border: 1px solid #00ff88;
}
.warning-box {
    background: #fff3cd; border: 1px solid #ffc107;
    padding: 0.8rem; border-radius: 8px; color: #856404;
}
.success-badge { color: #28a745; font-weight: bold; }
.failed-badge { color: #dc3545; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# ── Auth Pages ────────────────────────────────────────────────────────

def page_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## 🐾 Dog-Cat API Platform")
        st.markdown("### Welcome! Please sign in or register.")
        tab1, tab2 = st.tabs(["🔑 Login", "📝 Register"])

        with tab1:
            with st.form("login_form"):
                email = st.text_input("Email", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True)
                if submitted:
                    if not email or not password:
                        st.error("Please fill in all fields")
                    else:
                        data, code = api_post("/auth/login", {"email": email, "password": password})
                        if code == 200:
                            st.session_state.token = data["access_token"]
                            st.session_state.user = data["user"]
                            st.success("Login successful!")
                            st.rerun()
                        else:
                            st.error(data.get("detail", "Login failed"))

        with tab2:
            with st.form("register_form"):
                name = st.text_input("Full Name", placeholder="John Doe")
                email = st.text_input("Email", placeholder="you@example.com", key="reg_email")
                password = st.text_input("Password", type="password", key="reg_pass")
                confirm = st.text_input("Confirm Password", type="password")
                submitted = st.form_submit_button("Create Account", use_container_width=True)
                if submitted:
                    if not name or not email or not password:
                        st.error("Please fill in all fields")
                    elif password != confirm:
                        st.error("Passwords do not match")
                    elif len(password) < 6:
                        st.error("Password must be at least 6 characters")
                    else:
                        data, code = api_post("/auth/register", {"name": name, "email": email, "password": password})
                        if code == 200:
                            st.session_state.token = data["access_token"]
                            st.session_state.user = data["user"]
                            st.success("Account created! Welcome!")
                            st.rerun()
                        else:
                            st.error(data.get("detail", "Registration failed"))

# ── Dashboard Home ────────────────────────────────────────────────────────────

def page_home():
    token = st.session_state.token
    user_data, _ = api_get("/auth/me", token)
    usage_data, _ = api_get("/keys/list", token)

    st.markdown(f"## 👋 Welcome back, {user_data.get('name', 'User')}!")

    col1, col2, col3, col4 = st.columns(4)
    credits = user_data.get("credits", 0)

    with col1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">💳 {credits:.1f}</div>
            <div class="metric-label">Credits Remaining</div>
        </div>""", unsafe_allow_html=True)

    # Get usage stats
    logs_data, code = api_get("/keys/list", token)
    total_calls, total_tokens, calls_today = 0, 0, 0

    # Fetch usage logs summary
    try:
        r = requests.get(f"{API_BASE}/v1/usage-summary", headers={"Authorization": f"Bearer {token}"}, timeout=5)
        if r.status_code == 200:
            summary = r.json()
            total_calls = summary.get("total_calls", 0)
            total_tokens = summary.get("total_tokens", 0)
            calls_today = summary.get("calls_today", 0)
    except Exception:
        pass

    with col2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">📊 {total_calls}</div>
            <div class="metric-label">Total API Calls</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">🔢 {total_tokens}</div>
            <div class="metric-label">Total Tokens Used</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">📅 {calls_today}</div>
            <div class="metric-label">Calls Today</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Classification functionality with real AI model
    st.markdown("### 🧪 Classify Image — Real AI Model")
    
    # Check if we have a stored API key
    stored_api_key = st.session_state.get("temp_api_key", "")
    
    if stored_api_key:
        st.success("✅ API key loaded! Ready to classify images.")
        st.info(f"Using key: {stored_api_key[:10]}...")
    
    uploaded = st.file_uploader("Upload a dog or cat image to classify", type=["jpg", "jpeg", "png", "webp"])
    
    # API key input field
    col1, col2 = st.columns([2, 1])
    with col1:
        api_key_input = st.text_input("Enter your API key", value=stored_api_key, type="password", help="Get your API key from the API Keys page")
    with col2:
        if st.button("🔑 Set Key", use_container_width=True):
            if api_key_input:
                st.session_state.temp_api_key = api_key_input
                st.success("✅ API key saved!")
                st.rerun()
    
    if uploaded and stored_api_key:
        st.image(uploaded, width=250)
        if st.button("🔍 Classify Image", type="primary"):
            with st.spinner("Analyzing image with AI model..."):
                # Prepare image for upload
                uploaded.seek(0)  # Reset file pointer
                files = {"image": (uploaded.name, uploaded, uploaded.type)}
                headers = {"X-API-Key": stored_api_key}
                
                # Call REAL classification API
                response = requests.post(
                    f"{API_BASE}/v1/classify",
                    headers=headers,
                    files=files,
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    
                    # Display exact JSON format requested
                    st.success("✅ Classification Complete!")
                    
                    # Show required JSON format
                    st.markdown("### 🎯 Classification Result")
                    st.code(f"""{{
  "prediction": "{result.get('prediction')}",
  "confidence": {result.get('confidence')}
}}""", language="json")
                    
                    # Also show additional details
                    st.markdown("### 📊 Additional Details")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Tokens Used", result.get("tokens_used", 0))
                    with col2:
                        st.metric("Credits Remaining", result.get("credits_remaining", 0))
                    with col3:
                        st.metric("Response Time", f"{result.get('response_time_ms', 0)}ms")
                        
                else:
                    # Handle error responses
                    try:
                        error_data = response.json()
                        if isinstance(error_data, dict) and "detail" in error_data:
                            st.error(f"❌ Classification Failed: {error_data['detail']}")
                        else:
                            st.error(f"❌ Classification Failed: {response.text}")
                    except:
                        st.error(f"❌ Classification Failed: HTTP {response.status_code}")
    
    elif uploaded and not stored_api_key:
        st.warning("⚠️ Please enter your API key above to classify images.")
        st.info("💡 Get your API key from the **API Keys** page and enter it here.")

# ── Sidebar & Routing ─────────────────────────────────────────────────────────

def main():
    if not is_logged_in():
        page_login()
        return

    user = st.session_state.get("user", {})
    with st.sidebar:
        st.markdown(f"### 🐾 Dog-Cat API")
        st.markdown(f"👤 **{user.get('name', 'User')}**")
        st.markdown(f"💳 Credits: **{user.get('credits', 0):.1f}**")
        st.markdown("---")

        page = st.radio("Navigation", [
            "Dashboard",
            "API Keys",
            "Usage Logs",
            "Credits",
            "API Docs"
        ], label_visibility="collapsed")

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()

    if page == "Dashboard":
        page_home()
    elif page == "API Keys":
        page_api_keys()
    elif page == "Usage Logs":
        page_usage_logs()
    elif page == "Credits":
        page_credits()
    elif page == "API Docs":
        page_api_docs()

# ── API Keys Page ─────────────────────────────────────────────────────

def page_api_keys():
    token = st.session_state.token
    st.markdown("## 🔑 API Keys")

    # Generate new key
    with st.expander("➕ Generate New API Key", expanded=False):
        with st.form("gen_key_form"):
            key_name = st.text_input("Key Name", placeholder="My Production Key")
            rate_limit = st.number_input("Rate Limit (calls/day)", min_value=1, max_value=10000, value=100)
            submitted = st.form_submit_button("Generate Key", type="primary")
            if submitted:
                if not key_name:
                    st.error("Please provide a key name")
                else:
                    data, code = api_post("/keys/generate", {"key_name": key_name, "rate_limit_per_day": int(rate_limit)}, token)
                    if code == 200:
                        st.success("✅ API Key generated successfully!")
                        st.markdown('<div class="warning-box">⚠️ <strong>IMPORTANT:</strong> Copy this key now. It will NEVER be shown again!</div>', unsafe_allow_html=True)
                        st.markdown(f'<div class="api-key-box">{data["api_key"]}</div>', unsafe_allow_html=True)
                        st.code(data["api_key"], language=None)
                    else:
                        st.error(data.get("detail", "Failed to generate key"))

    st.markdown("### Your API Keys")
    data, code = api_get("/keys/list", token)
    if code != 200:
        st.error("Failed to load API keys")
        return
    if not data:
        st.info("You have no API keys yet. Generate one above!")
        return

    for key in data:
        status_icon = "🟢" if key["is_active"] else "🔴"
        with st.expander(f"{status_icon} {key['key_name']} — {key['key_prefix']}"):
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Status", "Active" if key["is_active"] else "Revoked")
            col2.metric("Rate Limit", f"{key['rate_limit_per_day']}/day")
            col3.metric("Calls Today", key["calls_today"])
            col4.metric("Created", str(key["created_at"])[:10] if key["created_at"] else "—")
            st.caption(f"Last used: {key['last_used_at'] or 'Never'}")
            if key["is_active"]:
                if st.button(f"🗑️ Revoke Key", key=f"revoke_{key['id']}"):
                    result, code2 = api_delete(f"/keys/{key['id']}/revoke", token)
                    if code2 == 200:
                        st.success("Key revoked!")
                        st.rerun()
                    else:
                        st.error(result.get("detail", "Failed to revoke"))

# ── Usage Logs Page ───────────────────────────────────────────────────

def page_usage_logs():
    token = st.session_state.token
    st.markdown("## 📊 Usage Logs")

    col1, col2 = st.columns(2)
    with col1:
        date_from = st.date_input("From Date", value=datetime.today() - timedelta(days=30))
    with col2:
        date_to = st.date_input("To Date", value=datetime.today())

    params = f"?date_from={date_from}&date_to={date_to}&limit=200"
    data, code = api_get(f"/v1/my-usage{params}", token)

    if code != 200:
        # Fallback: try admin-style endpoint (user sees own logs via a user endpoint)
        st.info("Loading your usage logs...")
        data = {"data": [], "total": 0}

    logs = data.get("data", []) if isinstance(data, dict) else []

    if logs:
        df = pd.DataFrame(logs)
        # Summary stats
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Calls", len(df))
        col2.metric("Total Tokens", int(df["tokens_used"].sum()) if "tokens_used" in df else 0)
        if "confidence" in df and len(df) > 0:
            col3.metric("Avg Confidence", f"{df['confidence'].mean():.2%}")
        if "response_time_ms" in df and len(df) > 0:
            col4.metric("Avg Response Time", f"{df['response_time_ms'].mean():.0f}ms")

        st.markdown("---")

        # Chart
        if "timestamp" in df:
            df["date"] = pd.to_datetime(df["timestamp"]).dt.date
            daily = df.groupby("date").size().reset_index(name="calls")
            fig = px.line(daily, x="date", y="calls", title="API Calls Over Time", markers=True)
            fig.update_layout(height=300)
            st.plotly_chart(fig, use_container_width=True)

        # Table
        st.markdown("### Detailed Logs")
        display_cols = ["timestamp", "prediction", "confidence", "tokens_used", "credits_deducted", "response_time_ms", "status"]
        available_cols = [c for c in display_cols if c in df.columns]
        st.dataframe(df[available_cols], use_container_width=True, hide_index=True)
    else:
        st.info("No usage logs found for selected date range.")

# ── Credits Page ──────────────────────────────────────────────────────

def page_credits():
    token = st.session_state.token
    user_data, _ = api_get("/auth/me", token)
    st.markdown("## 💳 Credits")

    balance = user_data.get("credits", 0)
    st.markdown(f"""<div class="metric-card" style="max-width:300px">
        <div class="metric-value">💰 {balance:.2f}</div>
        <div class="metric-label">Current Credit Balance</div>
    </div>""", unsafe_allow_html=True)

    st.info("💡 To add credits, contact your platform administrator.")
    st.markdown("---")
    st.markdown("### 📋 Transaction History")

    data, code = api_get("/v1/my-transactions", token)
    if code == 200 and data:
        txns = data if isinstance(data, list) else data.get("data", [])
        if txns:
            df = pd.DataFrame(txns)
            if "amount" in df.columns:
                df["type_icon"] = df["transaction_type"].apply(lambda x: "⬆️ Top-up" if x == "topup" else "⬇️ Deduction")
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No transactions yet.")
    else:
        st.info("No transaction history available.")

def page_api_docs():
    st.markdown("## 📖 API Documentation")
    
    st.markdown("### 🔗 Base URL")
    st.code("http://localhost:8000", language=None)
    
    st.markdown("### 📌 Classify Endpoint")
    st.markdown("""
| Field | Value |
|---|---|
| Method | `POST` |
| URL | `/v1/classify` |
| Auth | `X-API-Key: your-api-key` |
| Body | `multipart/form-data` with `image` field |
""")
    
    st.markdown("### 🐍 Python Example")
    st.code("""
import requests

API_KEY = "dc-your-api-key-here"
IMAGE_PATH = "my_photo.jpg"

with open(IMAGE_PATH, "rb") as f:
    response = requests.post(
        "http://localhost:8000/v1/classify",
        headers={"X-API-Key": API_KEY},
        files={"image": f}
    )

result = response.json()
print(f"Prediction: {result['prediction']}")
print(f"Confidence: {result['confidence']:.2%}")
""", language="python")

if __name__ == "__main__":
    main()
