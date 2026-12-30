import time
import inspect
from datetime import date
import pandas as pd
import streamlit as st
from streamlit_cookies_controller import (
    CookieController,
    RemoveEmptyElementContainer,
)
from src.database import (
    authenticate_user,
    get_user_businesses,
    get_user_business_role,
    get_business_products,
    add_sale,
    get_sales_history,
    get_total_revenue,
    get_total_profit,
    get_total_sales,
    get_average_transaction_value,
    get_monthly_revenue,
    create_login_session,
    get_user_from_session,
    delete_login_session,
    get_business_id,
    add_product,
    restock_product,
    get_business_name,
    save_chat_message,
    get_chat_messages,
    clear_chat_messages,
)

from src.ai_engine import get_ai_response


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="VisionAI | Enterprise Console",
    page_icon="\U0001F916",
    layout="wide",
    initial_sidebar_state="expanded",
)
cookie_controller = CookieController()

RemoveEmptyElementContainer()
# ============================================================
# 2. AWS-INSPIRED CONSOLE STYLING
# ============================================================

st.markdown(
    """
    <style>
    /* Main workspace */
    .stApp {
        background: #F2F3F3;
        color: #16191F;
    }

    .main .block-container {
        max-width: 1500px;
        padding-top: 1.3rem;
        padding-bottom: 2.5rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: #131A22;
        border-right: 1px solid #303B49;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding-top: 0.8rem;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #FFFFFF;
    }

    .sidebar-brand {
        font-size: 1.35rem;
        font-weight: 750;
        color: #FFFFFF;
        letter-spacing: -0.3px;
        margin-bottom: 0.1rem;
    }

    .sidebar-subtitle {
        color: #AAB7B8;
        font-size: 0.70rem;
        font-weight: 700;
        letter-spacing: 1.3px;
        margin-bottom: 1.1rem;
    }

    .sidebar-section {
        color: #AAB7B8;
        font-size: 0.68rem;
        font-weight: 750;
        letter-spacing: 1px;
        text-transform: uppercase;
        margin-top: 0.85rem;
        margin-bottom: 0.35rem;
    }

    .account-panel {
        background: #1B2531;
        border: 1px solid #303B49;
        border-radius: 7px;
        padding: 0.65rem 0.7rem;
        margin-bottom: 0.5rem;
    }

    .account-name {
        color: #FFFFFF;
        font-size: 0.88rem;
        font-weight: 650;
    }

    .account-role {
        color: #AAB7B8;
        font-size: 0.76rem;
        margin-top: 0.12rem;
    }

    /* --------------------------------------------------------
       SIDEBAR NAVIGATION
       Secondary buttons = inactive pages.
       Primary button = active page.
       -------------------------------------------------------- */

    [data-testid="stSidebar"] .stButton > button {
        background: transparent !important;
        color: #EAEDED !important;
        border: 1px solid transparent !important;
        border-left: 3px solid transparent !important;
        border-radius: 4px !important;
        min-height: 2.35rem;
        padding: 0.42rem 0.65rem;
        text-align: left;
        font-size: 0.86rem;
        font-weight: 550;
        transition: background 0.12s ease;
    }

    /* Hover effect for inactive navigation items */
    [data-testid="stSidebar"] .stButton > button:hover {
        background: #232F3E !important;
        color: #FFFFFF !important;
        border-left-color: #68778A !important;
    }

    /* Active page: Streamlit primary button */
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: rgba(255, 153, 0, 0.14) !important;
        color: #FF9900 !important;
        border: 1px solid transparent !important;
        border-left: 3px solid #FF9900 !important;
        font-weight: 750 !important;
    }

    [data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
        background: rgba(255, 153, 0, 0.20) !important;
        color: #FFFFFF !important;
        border-left-color: #FF9900 !important;
    }

    [data-testid="stSidebar"] .stButton > button:focus {
        box-shadow: none !important;
        outline: 1px solid #8795A5 !important;
        outline-offset: 1px;
    }

    /* --------------------------------------------------------
       SELECTBOX CONTRAST FIX
       Selected values: white text on dark background.
       Dropdown options: dark text on white background.
       -------------------------------------------------------- */

    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background: #1E293B !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 5px !important;
        min-height: 2.35rem;
        color: #FFFFFF !important;
    }

    /* Selected value and placeholder */
    [data-testid="stSidebar"] [data-baseweb="select"] span,
    [data-testid="stSidebar"] [data-baseweb="select"] div,
    [data-testid="stSidebar"] [data-baseweb="select"] input {
        color: #FFFFFF !important;
        -webkit-text-fill-color: #FFFFFF !important;
    }

    /* Dropdown arrow */
    [data-testid="stSidebar"] [data-baseweb="select"] svg {
        fill: #FFFFFF !important;
        color: #FFFFFF !important;
    }

    /* Dropdown popup: white background */
    [data-baseweb="popover"] {
        background: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
    }

    [data-baseweb="popover"] > div {
        background: #FFFFFF !important;
    }

    /* Dropdown option text */
    [data-baseweb="popover"] [role="listbox"],
    [data-baseweb="popover"] [role="option"],
    [data-baseweb="popover"] [role="option"] * {
        background: #FFFFFF;
        color: #0F172A !important;
        -webkit-text-fill-color: #0F172A !important;
    }

    /* Dropdown option hover */
    [data-baseweb="popover"] [role="option"]:hover {
        background: #E2E8F0 !important;
    }

    /* Selected dropdown option */
    [data-baseweb="popover"] [aria-selected="true"] {
        background: #DBEAFE !important;
        color: #0F172A !important;
    }

    /* Sidebar helper text */
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #AAB7B8 !important;
        -webkit-text-fill-color: #AAB7B8 !important;
    }

    /* Sidebar separators */
    [data-testid="stSidebar"] hr {
        border-color: #303B49;
        margin: 0.65rem 0;
    }

    /* Top header */
    .console-header {
        background: #FFFFFF;
        border: 1px solid #D5DBDB;
        border-radius: 7px;
        padding: 0.75rem 1rem;
        margin-bottom: 1.15rem;
    }

    .console-eyebrow {
        color: #545B64;
        font-size: 0.70rem;
        font-weight: 750;
        letter-spacing: 1px;
        text-transform: uppercase;
    }

    .console-title {
        color: #16191F;
        font-size: 1.55rem;
        font-weight: 750;
        margin-top: 0.12rem;
        line-height: 1.25;
    }

    .console-context {
        color: #545B64;
        font-size: 0.82rem;
        margin-top: 0.2rem;
    }

    /* Content cards */
    .console-card {
        background: #FFFFFF;
        border: 1px solid #D5DBDB;
        border-radius: 7px;
        padding: 1rem 1.05rem;
        margin-bottom: 0.8rem;
    }

    .card-label {
        color: #545B64;
        font-size: 0.76rem;
        font-weight: 650;
        margin-bottom: 0.45rem;
    }

    .card-value {
        color: #16191F;
        font-size: clamp(1.15rem, 2vw, 1.75rem);
        font-weight: 750;
        line-height: 1.35;
        white-space: normal;
        overflow-wrap: anywhere;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.4px;
    }

    .card-note {
        color: #687078;
        font-size: 0.73rem;
        margin-top: 0.35rem;
    }

    .section-heading {
        color: #16191F;
        font-size: 1.08rem;
        font-weight: 750;
        margin: 1rem 0 0.55rem 0;
    }

    .muted-text {
        color: #545B64;
        font-size: 0.86rem;
    }

    /* Standard buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 5px;
        font-weight: 650;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: #FF9900;
        border: 1px solid #E88B00;
        color: #16191F;
    }

    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {
        background: #EC8B00;
        border-color: #D47D00;
        color: #16191F;
    }

    /* Keep sidebar active navigation styling independent */
    [data-testid="stSidebar"] .stButton > button[kind="primary"] {
        background: rgba(255, 153, 0, 0.14) !important;
        color: #FF9900 !important;
        border-left: 3px solid #FF9900 !important;
    }

/* --------------------------------------------------------
   ENTERPRISE FORM FOCUS STYLING
   -------------------------------------------------------- */

    /* Normal field borders */
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    [data-testid="stNumberInput"] input,
    [data-testid="stDateInput"] input,
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        border: 1px solid #CBD5E1 !important;
        border-radius: 6px !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }

    /* Blue focus ring instead of red */
    [data-baseweb="select"] > div:focus-within,
    [data-baseweb="input"] > div:focus-within,
    [data-testid="stNumberInput"] input:focus,
    [data-testid="stDateInput"] input:focus,
    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: #2563EB !important;
        box-shadow: 0 0 0 2px rgba(37, 99, 235, 0.18) !important;
        outline: none !important;
    }

    /* Data tables */
    [data-testid="stDataFrame"],
    [data-testid="stTable"] {
        background: #FFFFFF;
        border: 1px solid #D5DBDB;
        border-radius: 6px;
    }

    [data-testid="stMetricValue"] {
        font-size: clamp(1.25rem, 2vw, 1.75rem);
        font-variant-numeric: tabular-nums;
        white-space: normal;
    }

    /* Hide Deploy and footer */
    [data-testid="stDeployButton"] {
        display: none !important;
    }

    footer {
        visibility: hidden;
    }

    /* Keep sidebar toggle visible */
    [data-testid="stSidebarCollapsedControl"] {
        display: flex !important;
        visibility: visible !important;
    }

    @media (max-width: 760px) {
        .main .block-container {
            padding-left: 0.8rem;
            padding-right: 0.8rem;
        }

        .console-title {
            font-size: 1.25rem;
        }

        .card-value {
            font-size: clamp(1.05rem, 4vw, 1.45rem);
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. SESSION STATE DEFAULTS
# ============================================================

DEFAULTS = {
    "user": None,
    "businesses": [],
    "business_id": None,
    "business_name": None,
    "business_role": None,
    "active_page": "Dashboard",
    "language": "English",
    "messages": [],
    "pending_sale": None,
    "quantity_version": 0,
    "sale_success_message": None,
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value
if st.session_state["user"] is None:
    saved_token = st.context.cookies.get("visionai_session")
    if saved_token:

        restored_user = get_user_from_session(saved_token)
        if restored_user:

            user_id = restored_user["user_id"]

            businesses = get_user_businesses(user_id)

            if businesses:

                st.session_state["user"] = restored_user
                st.session_state["businesses"] = businesses

                saved_business_id = st.query_params.get("business_id")

                selected_business = next(
                    (
                        item for item in businesses
                        if str(get_business_id(item)) == str(saved_business_id)
                    ),
                    businesses[0],
                )

                selected_business_id = get_business_id(selected_business)

                st.session_state["business_id"] = selected_business_id
                st.session_state["business_name"] = get_business_name(
                    selected_business
                )

                st.session_state["business_role"] = get_user_business_role(
                    user_id,
                    selected_business_id,
                )

            else:
                try:
                    cookie_controller.remove("visionai_session")
                except KeyError:
                    pass

                delete_login_session(saved_token)

        else:
            try:
                cookie_controller.remove("visionai_session")
            except KeyError:
                pass
# Restore the last selected page after browser refresh.
if st.session_state["user"] is not None:

    saved_page = st.query_params.get("page", "Dashboard")

    allowed_pages = [
        "Dashboard",
        "Chat Assistant",
        "Sales Management",
        "Product Management",
        "Document Processing",
        "Database Viewer",
    ]

    if st.session_state["business_role"] in ("owner", "manager"):
        allowed_pages.append("Data Analytics")

    if saved_page in allowed_pages:
        st.session_state["active_page"] = saved_page
    else:
        st.session_state["active_page"] = "Dashboard"
# ============================================================
# 4. HELPERS
# ============================================================

def money(value):
    try:
        return f"{float(value):,.6f}".rstrip("0").rstrip(".") + " ETB"
    except (TypeError, ValueError):
        return "0.00 ETB"


def number(value):
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def get_business_id(business):
    if isinstance(business, dict):
        return business.get("business_id", business.get("id"))
    return business[0]


def get_business_name(business):
    if isinstance(business, dict):
        return business.get(
            "business_name",
            business.get("name", "Unnamed workspace"),
        )
    return business[1] if len(business) > 1 else "Unnamed workspace"


def get_product_fields(product):
    if isinstance(product, dict):
        return {
            "product_id": product.get("product_id", product.get("id")),
            "product_name": product.get(
                "product_name",
                product.get("name", "Unknown"),
            ),
            "quantity": number(product.get("quantity", 0)),
            "selling_price": number(product.get("selling_price", 0)),
            "buying_price": number(product.get("buying_price", 0)),
        }

    return {
        "product_id": product[0],
        "product_name": product[1],
        "quantity": number(product[2]),
        "buying_price": number(product[3]),
        "selling_price": number(product[4]) if len(product) > 4 else 0,
    }


def get_ai_response_compatibly(user_id, messages, business_id, language):
    """Inspect the AI function before passing optional arguments."""

    try:
        signature = inspect.signature(get_ai_response)
    except (TypeError, ValueError):
        return get_ai_response(user_id, messages)

    parameters = signature.parameters

    accepts_kwargs = any(
        parameter.kind == inspect.Parameter.VAR_KEYWORD
        for parameter in parameters.values()
    )

    optional_arguments = {}

    if "business_id" in parameters or accepts_kwargs:
        optional_arguments["business_id"] = business_id

    if "language" in parameters or accepts_kwargs:
        optional_arguments["language"] = language

    return get_ai_response(
        user_id,
        messages,
        **optional_arguments,
    )


def show_header(page_title):
    business_name = st.session_state.get(
        "business_name",
        "No workspace",
    )
    role = st.session_state.get("business_role", "Unknown")
    language = st.session_state.get("language", "English")

    st.markdown(
        f"""
        <div class="console-header">
            <div class="console-eyebrow">
                VisionAI / Enterprise Console
            </div>
            <div class="console-title">{page_title}</div>
            <div class="console-context">
                Workspace: {business_name}
                &nbsp; | &nbsp; Role: {role.title()}
                &nbsp; | &nbsp; AI Response Language: {language}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_kpi(label, value, note=""):
    st.markdown(
        f"""
        <div class="console-card">
            <div class="card-label">{label}</div>
            <div class="card-value">{value}</div>
            <div class="card-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def get_current_products():
    return get_business_products(
        st.session_state["user"]["user_id"],
        st.session_state["business_id"],
    )


def get_current_role():
    return get_user_business_role(
        st.session_state["user"]["user_id"],
        st.session_state["business_id"],
    )


# ============================================================
# 5. LOGIN
# ============================================================

if st.session_state["user"] is None:

    st.markdown(
        """
        <div style="
            max-width: 650px;
            margin: 2.5rem auto 1rem auto;
            background: #FFFFFF;
            border: 1px solid #D5DBDB;
            border-radius: 9px;
            padding: 1.6rem 1.8rem;
        ">
            <div style="font-size: 1.7rem; font-weight: 800; color: #16191F;">
                \U0001F916 VisionAI
            </div>
            <div style="
                color: #545B64;
                font-size: 0.76rem;
                font-weight: 750;
                letter-spacing: 1.2px;
                margin-top: 0.2rem;
            ">
                ENTERPRISE COPILOT
            </div>
            <p style="color: #545B64; margin-top: 0.8rem;">
                Sign in to access your business workspace.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.form("login_form"):
        email = st.text_input("Email address")
        password = st.text_input("Password", type="password")

        submitted = st.form_submit_button(
            "Sign in",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        try:
            user = authenticate_user(email.strip(), password)

            if not user:
                st.error("Incorrect email or password.")

            else:
                if isinstance(user, dict):
                    user_id = user.get("user_id")
                    full_name = user.get("full_name", "User")
                    user_email = user.get("email", email.strip())

                else:
                    user_id = user[0]
                    full_name = user[1] if len(user) > 1 else "User"
                    user_email = user[2] if len(user) > 2 else email.strip()

                st.session_state["user"] = {
                    "user_id": user_id,
                    "full_name": full_name,
                    "email": user_email,
                }

                businesses = get_user_businesses(user_id)

                if not businesses:
                    st.session_state["user"] = None
                    st.error(
                        "Your account is not assigned to a business workspace."
                    )

                else:
                    st.session_state["businesses"] = businesses

                    first_business = businesses[0]
                    first_business_id = get_business_id(first_business)

                    st.session_state["business_id"] = first_business_id
                    st.session_state["business_name"] = get_business_name(
                        first_business
                    )

                    st.session_state["business_role"] = (
                        get_user_business_role(
                            user_id,
                            first_business_id,
                        )
                    )

                    session_token = create_login_session(user_id)

                    cookie_controller.set(
                        "visionai_session",
                        session_token,
                        max_age=7 * 24 * 60 * 60,
                        secure=False,
                        same_site="lax",
                    )
                    st.write("Cookie write requested")
                    st.write("Session token created:", bool(session_token))
                    time.sleep(1)
                    st.session_state["active_page"] = "Dashboard"
                    st.session_state["messages"] = []
                    st.session_state["pending_sale"] = None
                    st.rerun()

        except Exception as error:
            st.error(f"Sign-in failed: {error}")

    st.stop()


# ============================================================
# 6. SIDEBAR
# ============================================================

user = st.session_state["user"]

with st.sidebar:

    st.markdown(
        """
        <div class="sidebar-brand">\U0001F916 VisionAI</div>
        <div class="sidebar-subtitle">ENTERPRISE CONSOLE</div>
        """,
        unsafe_allow_html=True,
    )

    # Account
    st.markdown(
        '<div class="sidebar-section">Account</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="account-panel">
            <div class="account-name">{user["full_name"]}</div>
            <div class="account-role">
                {st.session_state["business_role"].title()}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Workspace selector
    st.markdown(
        '<div class="sidebar-section">Workspace</div>',
        unsafe_allow_html=True,
    )

    business_options = st.session_state["businesses"]

    business_labels = [
        get_business_name(item)
        for item in business_options
    ]

    selected_index = 0

    for index, item in enumerate(business_options):
        if get_business_id(item) == st.session_state["business_id"]:
            selected_index = index
            break

    selected_business_name = st.selectbox(
        "Workspace",
        business_labels,
        index=selected_index,
        label_visibility="collapsed",
        key="workspace_selector",
    )

    selected_business = business_options[
        business_labels.index(selected_business_name)
    ]

    selected_business_id = get_business_id(selected_business)

    if selected_business_id != st.session_state["business_id"]:

        st.session_state["business_id"] = selected_business_id
        st.session_state["business_name"] = selected_business_name
        st.query_params["business_id"] = str(selected_business_id)

        st.session_state["business_role"] = get_user_business_role(
            user["user_id"],
            selected_business_id,
        )

        st.session_state["active_page"] = "Dashboard"
        st.session_state["messages"] = []
        st.session_state["pending_sale"] = None

        st.rerun()

    # Navigation
    role = str(st.session_state["business_role"]).lower()

    navigation_items = [
        ("\U0001F4CA", "Dashboard"),
        ("\U0001F4AC", "Chat Assistant"),
        ("\U0001F9FE", "Sales Management"),
        ("\U0001F4E6", "Product Management"),
    ]

    if role in ("owner", "manager"):
        navigation_items.append(
            ("\U0001F4C8", "Data Analytics")
        )

    navigation_items.extend(
        [
            ("\U0001F4C4", "Document Processing"),
            ("", "Database Viewer"),
        ]
    )

    st.markdown(
        '<div class="sidebar-section">Navigation</div>',
        unsafe_allow_html=True,
    )

    # Navigation uses real Streamlit buttons.
    # Primary button styling identifies the active page.
    for icon, page_name in navigation_items:

        is_active = (
            st.session_state["active_page"] == page_name
        )

        if st.button(
            f"{icon}  {page_name}",
            key=f"nav_{page_name}",
            use_container_width=True,
            type="primary" if is_active else "secondary",
        ):

            if not is_active:
                st.session_state["active_page"] = page_name
                st.session_state["pending_sale"] = None

                st.query_params["page"] = page_name

                st.rerun()

    # AI response language
    st.markdown(
        '<div class="sidebar-section">AI Response Language</div>',
        unsafe_allow_html=True,
    )

    language_options = [
        "English",
        "Amharic",
        "Afaan Oromoo",
        "Tigrinya",
    ]

    selected_language = st.selectbox(
        "AI Response Language",
        language_options,
        index=language_options.index(
            st.session_state["language"]
        ),
        label_visibility="collapsed",
        key="language_selector",
    )

    if selected_language != st.session_state["language"]:
        st.session_state["language"] = selected_language
        st.rerun()

    st.caption(
        "Controls the language used by the AI assistant."
    )

    st.markdown("<hr>", unsafe_allow_html=True)
    # Logout
    # Logout
    if st.button(
        "Sign out",
        key="logout_button",
        use_container_width=True,
    ):
        saved_token = st.context.cookies.get("visionai_session")
        if saved_token:
            delete_login_session(saved_token)
        try:
            cookie_controller.remove("visionai_session")
        except KeyError:
            pass
        time.sleep(1)
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

# ============================================================
# 7. CURRENT PAGE AND PERMISSIONS
# ============================================================

active_page = st.session_state["active_page"]
business_id = st.session_state["business_id"]
user_id = user["user_id"]

role = str(
    st.session_state["business_role"]
).lower()

try:
    current_role = get_current_role()

    st.session_state["business_role"] = current_role
    role = str(current_role).lower()

except Exception as error:
    st.error(
        f"Could not verify your workspace permissions: {error}"
    )
    st.stop()

if role not in ("owner", "manager") and active_page == "Data Analytics":
    st.session_state["active_page"] = "Dashboard"
    st.rerun()


# ============================================================
# 8. DASHBOARD
# ============================================================

if active_page == "Dashboard":
    show_header("Dashboard")
    try:
        if st.session_state.get("business_role") in ["owner", "manager"]:

            revenue = number(
                get_total_revenue(user_id, business_id)
            )

            profit = number(
                get_total_profit(user_id, business_id)
            )

            sales_count = int(
                get_total_sales(user_id, business_id) or 0
            )

            average_transaction = number(
                get_average_transaction_value(
                    user_id,
                    business_id,
                )
            )

            first_row = st.columns(2)

            with first_row[0]:
                show_kpi(
                    "Total Revenue",
                    money(revenue),
                    "Recorded sales revenue",
                )

            with first_row[1]:
                show_kpi(
                    "Total Profit",
                    money(profit),
                    "Revenue minus product cost",
                )

            second_row = st.columns(2)

            with second_row[0]:
                show_kpi(
                    "Total Sales",
                    f"{sales_count:,}",
                    "Number of completed sales",
                )

            with second_row[1]:
                show_kpi(
                    "Average Transaction",
                    money(average_transaction),
                    "Average revenue per sale",
                )

        else:
            st.info(
                "Financial performance metrics are available "
                "only to owners and managers."
            )

    except Exception as error:
        st.error(
            f"Could not load dashboard metrics: {error}"
        )
    try:
        products = get_current_products()

        product_data = [
            get_product_fields(product)
            for product in products
        ]

        if product_data:

            total_products = len(product_data)

            total_units = sum(
                item["quantity"]
                for item in product_data
            )

            low_stock = sorted(
                [
                    item for item in product_data
                    if item["quantity"] <= 5
                ],
                key=lambda item: item["quantity"],
            )

            overview_columns = st.columns(3)

            with overview_columns[0]:
                show_kpi(
                    "Products",
                    f"{total_products:,}",
                    "Products in this workspace",
                )

            with overview_columns[1]:
                show_kpi(
                    "Units in Stock",
                    f"{total_units:,.0f}",
                    "Combined inventory quantity",
                )

            with overview_columns[2]:
                show_kpi(
                    "Low Stock Items",
                    f"{len(low_stock):,}",
                    "Items with 5 units or fewer",
                )

            if low_stock:

                st.markdown("#### Stock alerts")

                low_stock_frame = pd.DataFrame(
                    [
                        {
                            "Product": item["product_name"],
                            "Quantity": item["quantity"],
                            "Status": (
                                "Out of Stock"
                                if item["quantity"] == 0
                                else "Low Stock"
                            ),
                            "Selling Price": money(
                                item["selling_price"]
                            ),
                        }
                        for item in low_stock
                    ]
                )

                st.dataframe(
                    low_stock_frame,
                    use_container_width=True,
                    hide_index=True,
                )

            else:
                st.success(
                    "No low-stock products at this time."
                )

        else:
            st.info(
                "There are no inventory products in this workspace yet."
            )

    except Exception as error:
        st.warning(
            f"Inventory overview is unavailable: {error}"
        )


# ============================================================
# 9. CHAT ASSISTANT
# ============================================================

elif active_page == "Chat Assistant":

    show_header("Chat Assistant")

    st.markdown(
        '<div class="muted-text">Ask questions about your business or request help analyzing information.</div>',
        unsafe_allow_html=True,
    )

    chat_context = (user_id, business_id)

    if st.session_state.get("chat_context") != chat_context:
        st.session_state["messages"] = get_chat_messages(
            user_id,
            business_id,
        )
        st.session_state["chat_context"] = chat_context

    for message in st.session_state["messages"]:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask VisionAI a question..."
    )

    if user_prompt:

        st.session_state["messages"].append(
            {
                "role": "user",
                "content": user_prompt,
            }
        )

        save_chat_message(
            user_id,
            business_id,
            "user",
            user_prompt,
        )

        with st.chat_message("user"):
            st.markdown(user_prompt)

        with st.chat_message("assistant"):

            with st.spinner("VisionAI is thinking..."):

                try:
                    response = get_ai_response_compatibly(
                        user_id,
                        st.session_state["messages"],
                        business_id,
                        st.session_state["language"],
                    )

                    if response is None:
                        response = (
                            "I could not generate a response. Please try again."
                        )

                    st.markdown(str(response))

                    st.session_state["messages"].append(
                        {
                            "role": "assistant",
                            "content": str(response),
                        }
                    )

                    save_chat_message(
                        user_id,
                        business_id,
                        "assistant",
                        str(response),
                    )

                except Exception as error:
                    st.error(
                        f"AI assistant error: {error}"
                    )

    if st.session_state["messages"]:

        if st.button(
            "Clear conversation",
            key="clear_chat",
        ):
            clear_chat_messages(
                user_id,
                business_id,
            )
            st.session_state["messages"] = []
            st.rerun()


# ============================================================
# 10. SALES MANAGEMENT
# ============================================================

elif active_page == "Sales Management":

    show_header("Sales Management")

    st.markdown(
        '<div class="muted-text">Create a sale, review the order, and confirm before recording it.</div>',
        unsafe_allow_html=True,
    )

    try:
        products = get_current_products()

        product_data = [
            get_product_fields(product)
            for product in products
        ]

        available_products = [
            item for item in product_data
            if item["quantity"] > 0
        ]

        if not available_products:

            st.warning(
                "There are no products with available stock."
            )

        else:

            st.markdown(
                '<div class="section-heading">Order details</div>',
                unsafe_allow_html=True,
            )

            version = st.session_state["quantity_version"]

            product_labels = [
                (
                    f'{item["product_name"]} '
                    f'- {item["quantity"]:,.0f} available'
                )
                for item in available_products
            ]

            selected_label = st.selectbox(
                "Select product",
                product_labels,
                key=f"sale_product_{version}",
            )

            selected_product = available_products[
                product_labels.index(selected_label)
            ]

            unit_price = number(
                selected_product["selling_price"]
            )

            available_stock = int(
                selected_product["quantity"]
            )

            st.caption(
                f"Selected product: {selected_product['product_name']}"
            )

            quantity = st.number_input(
                "Quantity",
                min_value=1,
                max_value=available_stock,
                value=1,
                step=1,
                key=f"sale_quantity_{version}",
            )

            sale_date = st.date_input(
                "Sale date",
                value=date.today(),
                key=f"sale_date_{version}",
            )

            # ------------------------------------------------
            # LIVE ORDER CALCULATIONS
            # ------------------------------------------------

            remaining_stock = max(
                0,
                available_stock - quantity,
            )

            total_amount = (
                unit_price * quantity
            )

            # ------------------------------------------------
            # LIVE ORDER SUMMARY
            # ------------------------------------------------

            st.markdown(
                '<div class="section-heading">Live order summary</div>',
                unsafe_allow_html=True,
            )

            summary_columns = st.columns(4)

            summary_items = [
                (
                    "Unit Price",
                    money(unit_price),
                    "Price per unit",
                ),
                (
                    "Quantity",
                    f"{quantity:,}",
                    "Units selected",
                ),
                (
                    "Remaining Stock",
                    f"{remaining_stock:,}",
                    "Units after sale",
                ),
                (
                    "Total Amount",
                    money(total_amount),
                    "Order total",
                ),
            ]

            for column, item in zip(
                summary_columns,
                summary_items,
            ):

                with column:
                    show_kpi(
                        item[0],
                        item[1],
                        item[2],
                    )

            # ------------------------------------------------
            # STEP 1: REVIEW SALE
            # ------------------------------------------------

            st.markdown(
                '<div class="section-heading">Review order</div>',
                unsafe_allow_html=True,
            )

            if st.button(
                "Review sale",
                type="primary",
                use_container_width=True,
                key="review_sale_button",
            ):
                st.session_state["sale_success_message"] = None

                if quantity > available_stock:

                    st.error(
                        "The requested quantity exceeds available stock."
                    )

                else:

                    st.session_state["pending_sale"] = {
                        "business_id": business_id,
                        "product_id": selected_product["product_id"],
                        "product_name": selected_product["product_name"],
                        "quantity": int(quantity),
                        "sale_date": sale_date.isoformat(),
                        "selling_price": unit_price,
                        "total": total_amount,
                    }

                    st.rerun()

            # ------------------------------------------------
            # STEP 2: CONFIRM SALE
            # ------------------------------------------------

            pending_sale = st.session_state.get(
                "pending_sale"
            )

            if pending_sale:

                st.markdown(
                    '<div class="section-heading">Confirm sale</div>',
                    unsafe_allow_html=True,
                )

                if pending_sale["business_id"] != business_id:

                    st.warning(
                        "Your workspace changed. Please review the sale again."
                    )

                    st.session_state["pending_sale"] = None

                else:

                    with st.container(border=True):

                        confirmation_columns = st.columns(2)

                        with confirmation_columns[0]:

                            st.write("**Product**")
                            st.write(
                                pending_sale["product_name"]
                            )

                            st.write("**Quantity**")
                            st.write(
                                pending_sale["quantity"]
                            )

                        with confirmation_columns[1]:

                            st.write("**Sale date**")
                            st.write(
                                pending_sale["sale_date"]
                            )

                            st.write("**Total amount**")
                            st.write(
                                money(pending_sale["total"])
                            )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:

                        confirm_sale = st.button(
                            "Confirm and record sale",
                            type="primary",
                            use_container_width=True,
                            key="confirm_sale_button",
                        )

                    with cancel_col:

                        cancel_sale = st.button(
                            "Cancel",
                            use_container_width=True,
                            key="cancel_sale_button",
                        )

                    if cancel_sale:

                        st.session_state["pending_sale"] = None
                        st.rerun()

                    if confirm_sale:

                        try:

                            items = [
                                {
                                    "product_id": pending_sale["product_id"],
                                    "quantity": pending_sale["quantity"],
                                }
                            ]
                            add_sale(
                                user_id,
                                business_id,
                                pending_sale["sale_date"],
                                items,
                            )
                            st.session_state["pending_sale"] = None
                            st.session_state["quantity_version"] += 1
                            st.session_state["sale_success_message"] = (
                                "Sale recorded successfully."
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Could not record sale: {error}"
                            )

    except Exception as error:

        st.error(
            f"Could not load Sales Management: {error}"
        )
    if st.session_state.get("sale_success_message"):
        st.success(
            st.session_state["sale_success_message"]
        )

    # ============================================================
    # SALES HISTORY
    # ============================================================

    st.markdown('<div class="section-heading">Sales History</div>', unsafe_allow_html=True)

    try:
        sales_history = get_sales_history(user_id, business_id, limit=50)

        if sales_history:
            history_data = [
                {
                    "Sale ID": sale[0],
                    "Product": sale[1],
                    "Quantity": sale[2],
                    "Unit Price (ETB)": sale[3],
                    "Total Amount (ETB)": sale[4],
                    "Sale Date": sale[5],
                }
                for sale in sales_history
            ]

            st.dataframe(
                history_data,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No sales have been recorded for this workspace yet.")

    except Exception as error:
        st.error(f"Could not load Sales History: {error}")

# ============================================================
# 11. PRODUCT MANAGEMENT
# ============================================================

elif active_page == "Product Management":

    show_header("Product Management")
    st.markdown(
        '<div class="muted-text">'
        'Manage products, inventory quantities, and stock replenishment.'
        '</div>',
        unsafe_allow_html=True,
    )

    try:
        products = get_current_products()

        # INVENTORY TABLE â€” ALL ROLES
        st.subheader("Current Inventory")
        if products:
            if role in ("owner", "manager"):
                inventory_data = [
                    {
                        "Product ID": product[0],
                        "Product": product[1],
                        "Quantity": product[2],
                        "Buying Price (ETB)": product[3],
                        "Selling Price (ETB)": product[4],
                    }
                    for product in products
                ]
            else:
                inventory_data = [
                    {
                        "Product ID": product[0],
                        "Product": product[1],
                        "Quantity": product[2],
                        "Selling Price (ETB)": product[4],
                    }
                    for product in products
                ]

            st.dataframe(
                inventory_data,
                use_container_width=True,
                hide_index=True,
            )

        else:
            st.info("No products have been added to this workspace.")

        # ADD AND RESTOCK â€” OWNERS AND MANAGERS ONLY
        if role in ("owner", "manager"):

            st.divider()
            st.subheader("Add New Product")
            with st.form("add_product_form"):
                if "product_form_version" not in st.session_state:
                    st.session_state["product_form_version"] = 0
                form_version = st.session_state.get("product_form_version", 0)
                product_name = st.text_input(
                    "Product Name",
                    key=f"product_name_{form_version}",
                )

                quantity = st.number_input(
                    "Initial Quantity",
                    min_value=0,
                    step=1,
                    value=1,
                    key=f"product_quantity_{form_version}",
                )

                buying_price = st.number_input(
                    "Buying Price (ETB)",
                    min_value=0.0,
                    value=None,
                    step=100.0,
                    placeholder="Enter buying price",
                    format="%.2f",
                    key=f"buying_price_{form_version}",
                )

                selling_price = st.number_input(
                    "Selling Price (ETB)",
                    min_value=0.0,
                    value=None,
                    step=100.0,
                    placeholder="Enter selling price",
                    format="%.2f",
                    key=f"selling_price_{form_version}",
                )

                add_submitted = st.form_submit_button(
                    "Add Product",
                    use_container_width=True,
                )


            if add_submitted:
                try:
                    if buying_price is None or selling_price is None:
                        raise ValueError(
                            "Please enter both buying and selling prices."
                        )

                    st.session_state["pending_add_product"] = {
                        "product_name": product_name,
                        "quantity": int(quantity),
                        "buying_price": float(buying_price),
                        "selling_price": float(selling_price),
                    }

                    st.rerun()

                except Exception as error:
                    st.error(f"Could not prepare product: {error}")


            if "pending_add_product" in st.session_state:
                pending = st.session_state["pending_add_product"]

                if pending["selling_price"] < pending["buying_price"]:
                    st.warning(
                        "Selling price is below buying price. "
                        "This product may generate a loss."
                    )
                elif pending["selling_price"] == pending["buying_price"]:
                    st.info(
                        "Selling price equals buying price. "
                        "There will be no gross profit."
                    )
                else:
                    st.success(
                        "Selling price is above buying price. "
                        "This product has a positive gross margin."
                    )

                st.warning(
                    f"Confirm adding {pending['product_name']} "
                    f"with quantity {pending['quantity']}?"
                )

                confirm_col, cancel_col = st.columns(2)

                with confirm_col:
                    if st.button("Confirm Add Product", key="confirm_add_product"):
                        try:
                            add_product(
                                user_id,
                                pending["product_name"],
                                pending["quantity"],
                                pending["buying_price"],
                                pending["selling_price"],
                                business_id,
                            )

                            st.session_state["product_success_message"] = (
                                "Product added successfully!"
                            )

                            st.session_state.pop("pending_add_product", None)
                            st.session_state.pop(f"product_name_{form_version}", None)
                            st.session_state.pop(f"product_quantity_{form_version}", None)
                            st.session_state.pop(f"buying_price_{form_version}", None)
                            st.session_state.pop(f"selling_price_{form_version}", None)
                            st.session_state["product_form_version"] = (
                                st.session_state.get("product_form_version", 0) + 1
                            )

                            st.rerun()

                        except Exception as error:
                            st.error(f"Could not add product: {error}")
                with cancel_col:
                    if st.button("Cancel", key="cancel_add_product"):
                        st.session_state.pop("pending_add_product", None)

                        st.session_state.pop(f"product_name_{form_version}", None)
                        st.session_state.pop(f"product_quantity_{form_version}", None)
                        st.session_state.pop(f"buying_price_{form_version}", None)
                        st.session_state.pop(f"selling_price_{form_version}", None)

                        st.session_state["product_form_version"] = (
                            st.session_state.get("product_form_version", 0) + 1
                        )

                        st.rerun()

            if "product_success_message" in st.session_state:
                st.success(st.session_state.pop("product_success_message"))

            # RESTOCK EXISTING PRODUCT
            st.divider()
            st.subheader("Restock Existing Product")

            if products:

                product_options = {
                    f"{p[1]} (ID: {p[0]})": p[0]
                    for p in products
                }

                with st.form("restock_product_form"):

                    selected_product = st.selectbox(
                        "Select Product",
                        options=list(product_options.keys()),
                    )

                    restock_form_version = st.session_state.get(
                        "restock_form_version", 0
                    )

                    additional_quantity = st.number_input(
                        "Additional Quantity",
                        min_value=1,
                        step=1,
                        value=1,
                        key=f"additional_quantity_{restock_form_version}",
                    )
                    restock_submitted = st.form_submit_button(
                        "Restock Product",
                        use_container_width=True,
                    )
                if restock_submitted:
                    st.session_state["pending_restock"] = {
                        "product_id": product_options[selected_product],
                        "product_name": selected_product,
                        "quantity": int(additional_quantity),
                    }

                    st.rerun()

                if "pending_restock" in st.session_state:
                    pending = st.session_state["pending_restock"]

                    st.warning(
                        f"Confirm restocking {pending['product_name']} "
                        f"with {pending['quantity']} additional units?"
                    )

                    confirm_col, cancel_col = st.columns(2)

                    with confirm_col:
                        if st.button("Confirm Restock", key="confirm_restock"):
                            try:
                                restock_product(
                                    user_id,
                                    pending["product_id"],
                                    pending["quantity"],
                                    business_id,
                                )

                                st.session_state["restock_success_message"] = (
                                    "Product restocked successfully!"
                                )

                                del st.session_state["pending_restock"]

                                st.session_state["restock_form_version"] = (
                                    st.session_state.get("restock_form_version", 0) + 1
                                )

                                st.rerun()

                            except Exception as error:
                                st.error(f"Could not restock product: {error}")

                    with cancel_col:
                        if st.button("Back", key="back_restock"):
                            st.session_state.pop("pending_restock", None)

                            st.session_state["restock_form_version"] = (
                                st.session_state.get("restock_form_version", 0) + 1
                            )

                            st.rerun()
                if "restock_success_message" in st.session_state:
                    st.success(
                        st.session_state.pop("restock_success_message")
                    )

            else:
                st.info("Add your first product before restocking.")
        else:
            st.info(
                "You have read-only access to inventory. "
                "Only owners and managers can add or restock products."
            )

    except Exception as error:
        st.error(f"Could not load Product Management: {error}")
# ============================================================
# 11. DATA ANALYTICS
# ============================================================

elif active_page == "Data Analytics":

    show_header("Data Analytics")

    if role not in ("owner", "manager"):
        st.error(
            "You do not have permission to view business analytics."
        )
        st.stop()
    try:
        if st.session_state["business_role"] in ["owner", "manager"]:

            revenue = number(
                get_total_revenue(user_id, business_id)
            )

            profit = number(
                get_total_profit(user_id, business_id)
            )

            sales_count = int(
                get_total_sales(user_id, business_id) or 0
            )

            average_transaction = number(
                get_average_transaction_value(
                    user_id,
                    business_id,
                )
            )

            profit_margin = (
                profit / revenue * 100
                if revenue > 0
                else 0
            )

            average_profit_per_sale = (
                profit / sales_count
                if sales_count > 0
                else 0
            )

            st.markdown("### Financial performance")

            financial_columns = st.columns(2)

            with financial_columns[0]:
                show_kpi(
                    "Revenue",
                    money(revenue),
                    "Total recorded revenue",
                )

            with financial_columns[1]:
                show_kpi(
                    "Profit",
                    money(profit),
                    "Total recorded profit",
                )

            financial_columns_2 = st.columns(2)

            with financial_columns_2[0]:
                show_kpi(
                    "Profit Margin",
                    f"{profit_margin:.2f}%",
                    "Profit divided by revenue",
                )

            with financial_columns_2[1]:
                show_kpi(
                    "Average Profit per Sale",
                    money(average_profit_per_sale),
                    "Profit divided by completed sales",
                )

            financial_columns_3 = st.columns(2)

            with financial_columns_3[0]:
                show_kpi(
                    "Number of Sales",
                    f"{sales_count:,}",
                    "Completed transactions",
                )

            with financial_columns_3[1]:
                show_kpi(
                    "Average Transaction",
                    money(average_transaction),
                    "Average revenue per transaction",
                )

        else:
            st.info(
                "Financial performance metrics are available "
                "only to owners and managers."
            )

    except Exception as error:
        st.error(
            f"Could not load financial analytics: {error}"
        )

    # Monthly revenue chart
    st.markdown("### Monthly Revenue")

    try:
        monthly_data = get_monthly_revenue(
            user_id,
            business_id,
        )

        if monthly_data:

            monthly_frame = pd.DataFrame(
                monthly_data,
                columns=["Month", "Revenue"],
            )

            monthly_frame["Revenue"] = pd.to_numeric(
                monthly_frame["Revenue"],
                errors="coerce",
            ).fillna(0)

            monthly_frame = monthly_frame.sort_values(
                "Month"
            )

            st.bar_chart(
                monthly_frame.set_index("Month"),
                y="Revenue",
                use_container_width=True,
            )

        else:
            st.info(
                "There is no monthly revenue data to chart yet."
            )

    except Exception as error:
        st.warning(
            f"Monthly revenue chart is unavailable: {error}"
        )

    # Inventory analysis
    st.markdown("### Inventory and Stock Analysis")

    try:
        products = get_current_products()

        product_data = [
            get_product_fields(product)
            for product in products
        ]

        if product_data:

            inventory_rows = []

            for item in product_data:

                quantity_in_stock = item["quantity"]
                selling_price = item["selling_price"]
                buying_price = item["buying_price"]

                inventory_rows.append(
                    {
                        "Product": item["product_name"],
                        "Quantity": quantity_in_stock,
                        "Buying Price": money(buying_price),
                        "Selling Price": money(selling_price),
                        "Stock Cost Value": money(
                            quantity_in_stock * buying_price
                        ),
                        "Potential Sales Value": money(
                            quantity_in_stock * selling_price
                        ),
                        "Potential Gross Profit": money(
                            quantity_in_stock
                            * (selling_price - buying_price)
                        ),
                        "Pricing Status": (
                            "Loss Warning"
                            if selling_price < buying_price
                            else "Break-even"
                            if selling_price == buying_price
                            else "Profitable"
                        ),
                    }
                )

            inventory_frame = pd.DataFrame(
                inventory_rows
            )

            st.dataframe(
                inventory_frame,
                use_container_width=True,
                hide_index=True,
            )

            total_stock_cost = sum(
                item["quantity"] * item["buying_price"]
                for item in product_data
            )

            total_potential_sales = sum(
                item["quantity"] * item["selling_price"]
                for item in product_data
            )

            stock_columns = st.columns(2)

            with stock_columns[0]:
                show_kpi(
                    "Inventory Cost Value",
                    money(total_stock_cost),
                    "Current quantity x buying price",
                )

            with stock_columns[1]:
                show_kpi(
                    "Potential Sales Value",
                    money(total_potential_sales),
                    "Current quantity x selling price",
                )

        else:
            st.info(
                "No inventory data is available."
            )

    except Exception as error:
        st.warning(
            f"Could not load inventory analytics: {error}"
        )


# ============================================================
# 12. DOCUMENT PROCESSING
# ============================================================

elif active_page == "Document Processing":

    show_header("Document Processing")

    st.markdown(
        """
        <div class="console-card">
            <div style="font-size: 1rem; font-weight: 750; color: #16191F;">
                Document workspace
            </div>
            <p class="muted-text">
                Upload a business document to prepare it for review and processing.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "docx", "txt", "csv", "xlsx"],
        help="Supported formats: PDF, DOCX, TXT, CSV, and XLSX.",
    )

    if uploaded_file is not None:

        st.success(
            f"Selected file: {uploaded_file.name}"
        )

        st.write("**File details**")
        st.write(f"File name: {uploaded_file.name}")
        st.write(f"File type: {uploaded_file.type or 'Unknown'}")
        st.write(f"File size: {uploaded_file.size:,} bytes")

        st.info(
            "The upload interface is ready. Document extraction and AI processing "
            "need to be connected to a document-processing backend."
        )

    else:
        st.info("Upload a document to begin.")


# ============================================================
# 13. DATABASE VIEWER
# ============================================================

elif active_page == "Database Viewer":

    show_header("Database Viewer")

    if role not in ("owner", "manager"):

        st.warning(
            "The Database Viewer is restricted to owners and managers."
        )

    else:

        st.markdown(
            """
            <div class="console-card">
                <div style="font-size: 1rem; font-weight: 750; color: #16191F;">
                    Database workspace
                </div>
                <p class="muted-text">
                    This section is reserved for authorized database inspection.
                    It does not expose raw database tables or execute SQL commands
                    in this interface.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.write("**Current workspace**")
        st.write(st.session_state["business_name"])

        st.write("**Signed-in account**")
        st.write(user["email"])

        st.write("**Access role**")
        st.write(role.title())

        st.info(
            "Connect approved read-only database functions here when you are "
            "ready to add table-level inspection."
        )


# ============================================================
# 14. FOOTER
# ============================================================

st.markdown(
    """
    <div style="
        border-top: 1px solid #D5DBDB;
        margin-top: 2rem;
        padding-top: 0.8rem;
        color: #687078;
        font-size: 0.75rem;
        text-align: center;
    ">
        VisionAI | Local Enterprise System
    </div>
    """,
    unsafe_allow_html=True,
)





