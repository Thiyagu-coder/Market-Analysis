import streamlit as st

def apply_ui():
    st.markdown("""
    <style>

    /* Hide Streamlit default UI */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Smooth page load */
    .block-container {
        animation: fadeIn 0.8s ease-in;
        padding-top: 1rem;
    }

    @keyframes fadeIn {
        from {opacity: 0; transform: translateY(12px);}
        to {opacity: 1; transform: translateY(0);}
    }

    /* Card design */
    .metric-card {
        background: white;
        padding: 16px;
        border-radius: 14px;
        box-shadow: 0 8px 20px rgba(0,0,0,0.06);
        transition: all 0.3s ease;
        margin-bottom: 12px;
    }

    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.12);
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg,#0f172a,#020617);
    }

    section[data-testid="stSidebar"] * {
        color: white !important;
    }

    /* Buttons */
    button {
        border-radius: 10px !important;
        height: 44px;
        font-size: 15px !important;
        font-weight: 600;
    }

    /* Dataframe */
    .stDataFrame {
        border-radius: 12px;
        overflow: hidden;
    }

    /* =========================
       MOBILE RESPONSIVE RULES
       ========================= */

    @media (max-width: 768px) {

        /* Reduce padding */
        .block-container {
            padding: 0.6rem;
        }

        /* Sidebar collapse */
        section[data-testid="stSidebar"] {
            width: 70px !important;
        }

        /* Hide sidebar text, show icons */
        section[data-testid="stSidebar"] span {
            display: none;
        }

        /* Titles smaller */
        h1 {
            font-size: 22px !important;
        }

        h2 {
            font-size: 18px !important;
        }

        h3 {
            font-size: 16px !important;
        }

        /* Cards full width */
        .metric-card {
            padding: 14px;
        }

        /* Inputs & buttons full width */
        input, select, textarea, button {
            width: 100% !important;
        }
    }

    </style>
    """, unsafe_allow_html=True)
