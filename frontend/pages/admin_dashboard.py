import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="Admin — Dog-Cat API Platform",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Helpers ───────────────────────────────────────────────────────────────────

def api_get(endpoint, token):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", headers={"Authorization": f"Bearer {token}"}, timeout=15)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def api_post(endpoint, data, token):
    try:
        r = requests.post(f"{API_BASE}{endpoint}", headers={"Authorization": f"Bearer {token}"}, json=data, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def api_put(endpoint, token):
    try:
        r = requests.put(f"{API_BASE}{endpoint}", headers={"Authorization": f"Bearer {token}"}, timeout=10)
        return r.json(), r.status_code
    except Exception as e:
        return {"detail": str(e)}, 500

def is_logged_in():
    return "admin_token" in st.session_state and st.session_state.admin_token

def logout():
    for k in ["admin_token", "admin_user"]:
        st.session_state.pop(k, None)
    st.rerun()

# ── CSS ───────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
.kpi-card {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    padding: 1.2rem; border-radius: 12px; color: white;
    text-align: center; margin-bottom: 1rem;
    border: 1px solid #0f3460;
}
.kpi-value { font-size: 1.8rem; font-weight: bold; color: #e94560; }
.kpi-label { font-size: 0.8rem; opacity: 0.75; margin-top: 0.3rem; }
.admin-badge {
    background: #e94560; color: white; padding: 2px 8px;
    border-radius: 4px; font-size: 0.75rem;
}
</style>
""", unsafe_allow_html=True)

# ── Login Page ────────────────────────────────────────────────────────────────

def page_login():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## 🛡️ Admin Portal")
        st.markdown("### Dog-Cat API Platform — Admin Access")
        with st.form("admin_login"):
            email = st.text_input("Admin Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login as Admin", use_container_width=True, type="primary")
            if submitted:
                try:
                    r = requests.post(f"{API_BASE}/auth/login", json={"email": email, "password": password}, timeout=10)
                    data = r.json()
                    if r.status_code == 200:
                        if data["user"]["role"] != "admin":
                            st.error("Access denied. Admin accounts only.")
                        else:
                            st.session_state.admin_token = data["access_token"]
                            st.session_state.admin_user = data["user"]
                            st.success("Welcome, Admin!")
                            st.rerun()
                    else:
                        st.error(data.get("detail", "Login failed"))
                except Exception as e:
                    st.error(f"Connection error: {e}")

# ── Stats Overview ────────────────────────────────────────────────────────────

def page_stats():
    token = st.session_state.admin_token
    st.markdown("## 📈 Platform Overview")

    data, code = api_get("/admin/stats", token)
    if code != 200:
        st.error(f"Failed to load stats: {data.get('detail', 'Unknown error')}")
        return

    # KPI Row 1
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['total_users']}</div>
            <div class="kpi-label">Total Users</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['active_users']}</div>
            <div class="kpi-label">Active Users</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['total_api_calls']}</div>
            <div class="kpi-label">Total API Calls</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['total_tokens_used']:,}</div>
            <div class="kpi-label">Total Tokens Used</div>
        </div>""", unsafe_allow_html=True)

    # KPI Row 2
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['calls_today']}</div>
            <div class="kpi-label">Calls Today</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['calls_this_week']}</div>
            <div class="kpi-label">Calls This Week</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['total_credits_issued']:.0f}</div>
            <div class="kpi-label">Credits Issued</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""<div class="kpi-card">
            <div class="kpi-value">{data['success_rate']}%</div>
            <div class="kpi-label">Success Rate</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")

    # Usage chart + user pie
    col_left, col_right = st.columns([2, 1])
    with col_left:
        usage_data, _ = api_get("/admin/usage?limit=200", token)
        logs = usage_data.get("data", []) if isinstance(usage_data, dict) else []
        if logs:
            df = pd.DataFrame(logs)
            df["date"] = pd.to_datetime(df["timestamp"]).dt.date
            daily = df.groupby("date").size().reset_index(name="calls")
            fig = px.bar(daily, x="date", y="calls", title="📅 API Calls per Day (Last 200 Calls)",
                        color_discrete_sequence=["#e94560"])
            fig.update_layout(height=350, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No usage data yet.")

    with col_right:
        usage_data, _ = api_get("/admin/usage?limit=500", token)
        logs = usage_data.get("data", []) if isinstance(usage_data, dict) else []
        if logs:
            df = pd.DataFrame(logs)
            user_calls = df.groupby("user_name").size().reset_index(name="calls").nlargest(10, "calls")
            fig = px.pie(user_calls, names="user_name", values="calls", title="🏆 Top Users by Calls")
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)


# ── User Management ───────────────────────────────────────────────────────────

def page_users():
    token = st.session_state.admin_token
    st.markdown("## 👥 User Management")

    # Create user form
    with st.expander("➕ Create New User"):
        with st.form("create_user_form"):
            col1, col2 = st.columns(2)
            with col1:
                name = st.text_input("Full Name")
                email = st.text_input("Email")
            with col2:
                password = st.text_input("Password", type="password")
                role = st.selectbox("Role", ["user", "admin"])
            submitted = st.form_submit_button("Create User", type="primary")
            if submitted:
                if not name or not email or not password:
                    st.error("All fields required")
                else:
                    data, code = api_post("/admin/users/create", {"name": name, "email": email, "password": password, "role": role}, token)
                    if code == 200:
                        st.success(f"User '{name}' created!")
                        st.rerun()
                    else:
                        st.error(data.get("detail", "Failed to create user"))

    st.markdown("---")
    data, code = api_get("/admin/users", token)
    if code != 200:
        st.error("Failed to load users")
        return

    users = [u for u in data if u["role"] == "user"]
    st.markdown(f"### All Users ({len(users)})")

    # Search
    search = st.text_input("🔍 Search by name or email", "")
    if search:
        users = [u for u in users if search.lower() in u["name"].lower() or search.lower() in u["email"].lower()]

    for u in users:
        status_icon = "🟢" if u["is_active"] else "🔴"
        with st.expander(f"{status_icon} {u['name']} — {u['email']} | 💳 {u['credits']:.1f} credits"):
            col1, col2, col3, col4, col5 = st.columns(5)
            col1.metric("Credits", f"{u['credits']:.1f}")
            col2.metric("Total Calls", u.get("total_calls", 0))
            col3.metric("Total Tokens", u.get("total_tokens", 0))
            col4.metric("Status", "Active" if u["is_active"] else "Suspended")
            col5.metric("Joined", str(u["created_at"])[:10] if u["created_at"] else "—")

            col_a, col_b = st.columns(2)
            with col_a:
                # Top-up credits
                amount = st.number_input("Credits to add", min_value=1.0, max_value=100000.0, value=100.0, step=10.0, key=f"topup_{u['id']}")
                if st.button(f"💳 Add Credits", key=f"add_{u['id']}", type="primary"):
                    result, code2 = api_post(f"/admin/users/{u['id']}/topup", {"amount": amount}, token)
                    if code2 == 200:
                        st.success(result["message"])
                        st.rerun()
                    else:
                        st.error(result.get("detail", "Failed"))
            with col_b:
                st.markdown("<br>", unsafe_allow_html=True)
                btn_label = "🔴 Suspend User" if u["is_active"] else "🟢 Activate User"
                if st.button(btn_label, key=f"toggle_{u['id']}"):
                    result, code2 = api_put(f"/admin/users/{u['id']}/toggle-status", token)
                    if code2 == 200:
                        st.success(result["message"])
                        st.rerun()
                    else:
                        st.error(result.get("detail", "Failed"))


# ── Usage Monitor ─────────────────────────────────────────────────────────────

def page_usage():
    token = st.session_state.admin_token
    st.markdown("## 📊 Usage Monitor")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        date_from = st.date_input("From", value=datetime.today() - timedelta(days=30))
    with col2:
        date_to = st.date_input("To", value=datetime.today())
    with col3:
        pred_filter = st.selectbox("Prediction", ["All", "dog", "cat"])
    with col4:
        status_filter = st.selectbox("Status", ["All", "success", "failed"])

    params = f"?date_from={date_from}&date_to={date_to}&limit=200"
    if pred_filter != "All":
        params += f"&prediction={pred_filter}"
    if status_filter != "All":
        params += f"&status_filter={status_filter}"

    data, code = api_get(f"/admin/usage{params}", token)
    if code != 200:
        st.error("Failed to load usage data")
        return

    logs = data.get("data", [])
    total = data.get("total", 0)

    st.markdown(f"**Showing {len(logs)} of {total} total records**")

    if logs:
        df = pd.DataFrame(logs)

        # Summary
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Records Shown", len(df))
        if "tokens_used" in df:
            col2.metric("Total Tokens", int(df["tokens_used"].sum()))
        if "response_time_ms" in df:
            col3.metric("Avg Response", f"{df['response_time_ms'].mean():.0f}ms")
        success_pct = (df["status"] == "success").mean() * 100 if "status" in df else 0
        col4.metric("Success Rate", f"{success_pct:.1f}%")

        # Table
        display_cols = ["timestamp", "user_name", "user_email", "prediction", "confidence",
                        "tokens_used", "credits_deducted", "response_time_ms", "image_size_bytes", "status"]
        available = [c for c in display_cols if c in df.columns]
        st.dataframe(df[available], use_container_width=True, hide_index=True)

        # Download
        csv = df[available].to_csv(index=False)
        st.download_button("⬇️ Download CSV", csv, "usage_logs.csv", "text/csv")
    else:
        st.info("No usage logs found for the selected filters.")


# ── Transactions Page ─────────────────────────────────────────────────────────

def page_transactions():
    token = st.session_state.admin_token
    st.markdown("## 💰 Credit Transactions")

    data, code = api_get("/admin/transactions?limit=200", token)
    if code != 200:
        st.error("Failed to load transactions")
        return

    txns = data.get("data", [])
    total = data.get("total", 0)
    st.markdown(f"**Showing {len(txns)} of {total} total transactions**")

    if txns:
        df = pd.DataFrame(txns)

        col1, col2, col3 = st.columns(3)
        topups = df[df["transaction_type"] == "topup"]["amount"].sum() if "transaction_type" in df else 0
        deductions = abs(df[df["transaction_type"] == "deduction"]["amount"].sum()) if "transaction_type" in df else 0
        col1.metric("Total Top-ups", f"{topups:.1f} credits")
        col2.metric("Total Deductions", f"{deductions:.1f} credits")
        col3.metric("Net Credits", f"{topups - deductions:.1f} credits")

        st.markdown("---")

        if "transaction_type" in df:
            df["type_display"] = df["transaction_type"].apply(lambda x: "⬆️ Top-up" if x == "topup" else "⬇️ Deduction")

        display_cols = ["created_at", "user_name", "user_email", "type_display", "amount", "description", "performed_by"]
        available = [c for c in display_cols if c in df.columns]
        st.dataframe(df[available], use_container_width=True, hide_index=True)

        csv = df[available].to_csv(index=False)
        st.download_button("⬇️ Download CSV", csv, "transactions.csv", "text/csv")
    else:
        st.info("No transactions found.")


# ── API Keys Overview ─────────────────────────────────────────────────────────

def page_api_keys():
    token = st.session_state.admin_token
    st.markdown("## 🔑 All API Keys")

    data, code = api_get("/admin/api-keys", token)
    if code != 200:
        st.error("Failed to load API keys")
        return

    if not data:
        st.info("No API keys found.")
        return

    df = pd.DataFrame(data)

    col1, col2, col3 = st.columns(3)
    total_keys = len(df)
    active_keys = df["is_active"].sum() if "is_active" in df else 0
    col1.metric("Total Keys", total_keys)
    col2.metric("Active Keys", int(active_keys))
    col3.metric("Inactive Keys", total_keys - int(active_keys))

    st.markdown("---")

    search = st.text_input("🔍 Search by user or key name", "")
    if search and not df.empty:
        mask = (
            df["user_name"].str.contains(search, case=False, na=False) |
            df["key_name"].str.contains(search, case=False, na=False) |
            df["user_email"].str.contains(search, case=False, na=False)
        )
        df = df[mask]

    display_cols = ["user_name", "user_email", "key_name", "key_prefix", "rate_limit_per_day",
                    "calls_today", "total_calls", "is_active", "created_at", "last_used_at"]
    available = [c for c in display_cols if c in df.columns]
    st.dataframe(df[available], use_container_width=True, hide_index=True)


# ── Sidebar & Routing ─────────────────────────────────────────────────────────

def main():
    if not is_logged_in():
        page_login()
        return

    admin = st.session_state.get("admin_user", {})
    with st.sidebar:
        st.markdown("## 🛡️ Admin Panel")
        st.markdown(f"👤 **{admin.get('name', 'Admin')}**")
        st.markdown('<span class="admin-badge">ADMIN</span>', unsafe_allow_html=True)
        st.markdown("---")

        page = st.radio("Navigation", [
            "📈 Overview",
            "👥 Users",
            "📊 Usage Monitor",
            "💰 Transactions",
            "🔑 API Keys"
        ], label_visibility="collapsed")

        st.markdown("---")
        st.markdown(f"🟢 Backend: [localhost:8000](http://localhost:8000/docs)")
        if st.button("🚪 Logout", use_container_width=True):
            logout()

    if page == "📈 Overview":
        page_stats()
    elif page == "👥 Users":
        page_users()
    elif page == "📊 Usage Monitor":
        page_usage()
    elif page == "💰 Transactions":
        page_transactions()
    elif page == "🔑 API Keys":
        page_api_keys()


if __name__ == "__main__":
    main()
