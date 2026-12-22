import streamlit as st
from streamlit_option_menu import option_menu
from components import dataset, detection, disease_tracking

st.set_page_config(
    page_title="leafGuard",
    page_icon="🍃",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.html(
    """<script>
    if (window.location.hash === "#sooty-mold") {
        window.history.replaceState(null, "", window.location.pathname + window.location.search);
    }
    </script>""",
    unsafe_allow_javascript=True,
)

GREEN = "#2E7D32"
TEAL = "#14B8A6"
THEME_COLORS = {
    "LIGHT": {
        "primaryColor": GREEN,
        "backgroundColor": "#F8FAF9",
        "secondaryBackgroundColor": "#FFFFFF",
        "textColor": "#1F2937",
    }
}

st.markdown(
    """
    <style>
    .block-container {
        width: 100%;
        max-width: 1100px;
        margin-inline: auto;
        padding: 1.5rem clamp(1rem, 3vw, 2rem) 3rem;
        box-sizing: border-box;
    }
    section[data-testid="stSidebar"] { display: none; }
    #MainMenu, footer, [data-testid="stToolbar"] { display: none !important; }
    body { font-family: Inter, sans-serif; }
    h1 { font-size: clamp(24px, 3vw, 32px) !important; color: #1F2937; }
    h2, h3 { color: #1F2937; }
    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 4px 16px rgba(31, 41, 55, 0.07);
        transition: transform 160ms ease, box-shadow 160ms ease;
    }
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 22px rgba(31, 41, 55, 0.10);
    }
    [data-testid="stBaseButton-primary"] {
        min-height: 44px; border-radius: 10px; background: #2E7D32; border-color: #2E7D32;
    }
    [data-testid="stBaseButton-secondary"] {
        min-height: 44px; border-radius: 10px; color: #2E7D32; border-color: #2E7D32;
    }
    [data-testid="stFileUploader"] section { border-radius: 12px; }
    [data-testid="stFileUploader"] button {
        min-height: 36px;
        padding-inline: 12px;
        white-space: nowrap;
        font-family: inherit;
    }
    .leafguard-header { display:flex; align-items:center; gap:12px; min-height:64px; }
    .leafguard-header img { width:42px; height:42px; object-fit:contain; }
    .leafguard-header h1 { margin:0; font-size:28px !important; font-weight:700; color:#2E7D32; }
    @media (max-width: 700px) {
        .block-container { width: 100%; padding: 1rem 1rem 2rem; }
        .leafguard-header h1 { font-size:24px !important; }
        [data-testid="stHorizontalBlock"] { gap: 0.75rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

brand_col, nav_col = st.columns([1, 1.5], vertical_alignment="center")
with brand_col:
    st.markdown(
        '<div class="leafguard-header"><img src="/app/static/images/icon.png" alt=""><h1>leafGuard</h1></div>',
        unsafe_allow_html=True,
    )

with nav_col:
    page = option_menu(
        None,
        ["Home", "Dataset", "Map"],
        icons=["house", "database", "map"],
        default_index=0,
        orientation="horizontal",
        styles={
            "container": {"padding": "0", "background-color": "transparent"},
            "icon": {"color": TEAL, "font-size": "16px"},
            "nav-link": {
                "font-size": "16px",
                "text-align": "center",
                "margin": "0 4px",
                "color": "#1F2937",
                "--hover-color": "#E8F5E9",
            },
            "nav-link-selected": {
                "color": GREEN,
                "font-weight": "600",
                "background-color": "transparent",
                "border-bottom": f"3px solid {GREEN}",
                "border-radius": "0",
            },
        },
    )

st.divider()

if page == "Home":
    detection.main(THEME_COLORS)
elif page == "Dataset":
    dataset.main()
else:
    disease_tracking.main(THEME_COLORS)
