import os

import streamlit as st
import streamlit_authenticator as stauth

from utils.db import supabase, check_and_increment_quota
from utils.validation import (
    is_valid_email,
    is_valid_scan_target,
    validate_password_strength,
    sanitize_filename,
)

# Security: Ensure COOKIE_KEY is set in production
COOKIE_KEY = os.getenv("COOKIE_KEY")
if not COOKIE_KEY:
    COOKIE_KEY = "default_dev_key_PLEASE_CHANGE"
    # In production, you should raise an error instead:
    # raise ValueError("COOKIE_KEY environment variable must be set")

# Page Config
st.set_page_config(page_title="Credential Exposure Monitor", page_icon="🛡️")

# --- Authentication Logic ---
# Fetch users for streamlit-authenticator (MVP approach: fetch all)
# In production, this authentication logic should be direct-to-db without loading all users.


def fetch_users():
    try:
        response = supabase.table("users").select("*").execute()
        return response.data
    except Exception as e:
        st.error(f"Database Connection Error: {e}")
        return []


users = fetch_users()
credentials = {"usernames": {}}

for user in users:
    credentials["usernames"][user["email"]] = {
        "email": user["email"],
        "name": user["email"],
        "password": user["password_hash"]  # Expecting hashed password
    }

authenticator = stauth.Authenticate(
    credentials,
    "cred_exposure_monitor",
    COOKIE_KEY,
    cookie_expiry_days=30
)

name, authentication_status, username = authenticator.login("Login", "main")

if authentication_status is False:
    st.error("Username/password is incorrect")
elif authentication_status is None:
    st.warning("Please enter your username and password")

    # Sign Up Stub (Minimal)
    st.markdown("---")
    st.subheader("New here?")
    new_email = st.text_input("Sign Up Email")
    new_password = st.text_input("Sign Up Password", type="password")
    if st.button("Create Account"):
        if new_email and new_password:
            # Validate email format
            if not is_valid_email(new_email):
                st.error("Please enter a valid email address.")
            else:
                # Validate password strength
                is_valid, error_msg = validate_password_strength(new_password)
                if not is_valid:
                    st.error(error_msg)
                else:
                    # Hash password
                    hashed_pw = stauth.Hasher([new_password]).generate()[0]
                    try:
                        supabase.table("users").insert({
                            "email": new_email.strip().lower(),
                            "password_hash": hashed_pw
                        }).execute()
                        st.success("Account created! Please log in.")
                    except Exception:
                        st.error("Error creating account. Please try again.")

elif authentication_status:
    authenticator.logout("Logout", "sidebar")

    # --- Main App ---
    st.title(f"Welcome, {name}")

    st.sidebar.header("Usage Quota")
    # Show current quota
    try:
        from utils.db import redis_client, get_user_quota_key
        key = get_user_quota_key(username)
        used = int(redis_client.get(key) or 0)
        st.sidebar.progress(min(used / 50, 1.0))
        st.sidebar.write(f"{used} / 50 scans used")
    except Exception:
        st.sidebar.warning("Quota service unavailable")

    st.header("Start New Scan")

    scan_target = st.text_input("Enter Domain or Upload CSV (Stub)")

    if st.button("Run Scan"):
        if not scan_target:
            st.warning("Please enter a target.")
        elif not is_valid_scan_target(scan_target):
            st.error("Please enter a valid email address or domain name.")
        else:
            # Sanitize input
            scan_target = scan_target.strip()

            # Check Quota
            if check_and_increment_quota(username):
                with st.spinner(f"Scanning for {scan_target}..."):

                    # 1. HIBP Scan (Email focus) defines the bulk of "credentials"
                    # For MVP, if input is domain, we might need to assume a vague search or ask for email.
                    # The prompt says "CSV/domain input -> split emails".
                    # For this step, we will handle a single input. If it looks like an email, scan it.
                    # If it's a domain, we might skip HIBP or search for "info@domain" as a stub?
                    # Let's stick to the prompt's simplicity: "Scan" input.

                    from utils.hibp_client import check_breaches
                    from utils.github_client import search_secrets

                    breaches = []
                    # Simple heuristic: is it an email?
                    if "@" in scan_target:
                        breaches = check_breaches(scan_target)

                    # 2. GitHub Search (Domain focus)
                    # If it's an email "alice@example.com", domain is "example.com"
                    domain = scan_target.split("@")[-1] if "@" in scan_target else scan_target
                    github_leaks = search_secrets(domain)

                    # Store Logic (Stub for DB persistence)
                    # In Day 3, we save this to Supabase 'scans' table.

                    # --- ML Risk Scoring ---
                    with st.spinner("Calculating Risk Profile (IsolationForest)..."):
                        from utils.ml_score import calculate_risk
                        risk_score = calculate_risk(breaches)

                        # Store in session state for potential report generation later
                        st.session_state['last_scan_result'] = {
                            "target": scan_target,
                            "breaches": breaches,
                            "github_leaks": github_leaks,
                            "risk_score": risk_score
                        }

                    st.success("Scan Complete!")
                    st.divider()

                    # --- Dashboard ---
                    from utils.risk_levels import is_critical
                    m1, m2, m3 = st.columns(3)
                    m1.metric("Risk Score", f"{int(risk_score*100)}/100",
                              delta="Critical" if is_critical(risk_score) else "Safe",
                              delta_color="inverse")
                    m2.metric("Total Breaches", len(breaches))
                    m3.metric("Public Leaks", len(github_leaks))

                    # --- Visuals ---
                    from utils.visuals import plot_breach_timeline
                    fig = plot_breach_timeline(breaches)
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)

                    # --- Export ---
                    from utils.report_generator import create_pdf
                    pdf_buffer = create_pdf(scan_target, breaches, github_leaks, risk_score)

                    safe_filename = sanitize_filename(scan_target)
                    st.download_button(
                        label="📄 Download PDF Report",
                        data=pdf_buffer,
                        file_name=f"report_{safe_filename}.pdf",
                        mime="application/pdf"
                    )

                    # --- Details Display ---
                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("Breaches (HIBP)")
                        if breaches:
                            for b in breaches:
                                b_date = b.get("BreachDate", "Unknown")
                                st.error(f"**{b.get('Name')}** ({b_date})")
                                with st.expander("Show Details"):
                                    st.caption(f"Data: {b.get('DataClasses', [])}")
                                    st.write(b.get("Description", "No description"))
                        else:
                            st.success("No known breaches found for this identity.")

                    with col2:
                        st.subheader("Public Code Leaks (GitHub)")
                        if github_leaks:
                            for leak in github_leaks:
                                st.warning(f"**{leak['repository']}**")
                                st.markdown(f"[View File]({leak['html_url']})")
                        else:
                            st.info("No obvious public code leaks found.")

            else:
                st.error("Quota exceeded! You have used your 50 free scans.")
                st.info("Upgrade to PRO for unlimited scans & deep monitoring.")

                from utils.billing import create_checkout_session
                # Hardcode a Price ID or use Env Var for MVP
                # Test Price ID needed here if running for real
                checkout_url = create_checkout_session(username)

                if checkout_url:
                    st.link_button("Upgrade Now ($29/mo)", checkout_url)
                else:
                    st.warning("Billing system is in test mode. Please contact support.")
