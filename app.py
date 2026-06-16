import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

# Set page config at the very beginning
st.set_page_config(
    page_title="Smart Traffic Management AI Agent",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Global CSS for premium design and aesthetics
def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700;800&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Header Styling */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        color: #FFFFFF;
    }
    
    /* Glowing Title */
    .glowing-title {
        font-family: 'Outfit', sans-serif;
        font-size: 2.6rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00F2FE 0%, #4FACFE 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        text-shadow: 0 0 20px rgba(0, 242, 254, 0.2);
    }
    
    .subtitle {
        font-size: 1.1rem;
        color: #A0AEC0;
        margin-bottom: 2rem;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background-color: #0E1117;
        border-right: 1px solid rgba(255, 255, 255, 0.05);
    }
    
    /* Glassmorphism Cards */
    .glass-card {
        background: rgba(30, 41, 59, 0.45);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .glass-card:hover {
        transform: translateY(-4px);
        border-color: rgba(0, 242, 254, 0.3);
    }
    
    /* Traffic Lights Custom CSS */
    .traffic-light-container {
        display: flex;
        flex-direction: column;
        align-items: center;
        background: #1A1C28;
        padding: 10px;
        border-radius: 20px;
        width: 80px;
        border: 2px solid #2D3748;
    }
    .light {
        width: 40px;
        height: 40px;
        border-radius: 50%;
        margin: 5px 0;
        background-color: #2D3748;
        box-shadow: inset 0 0 10px rgba(0,0,0,0.8);
        transition: all 0.4s ease;
    }
    .light-red.active {
        background-color: #FF4D4D;
        box-shadow: 0 0 20px #FF4D4D, inset 0 0 5px rgba(255,255,255,0.6);
    }
    .light-yellow.active {
        background-color: #FFAE42;
        box-shadow: 0 0 20px #FFAE42, inset 0 0 5px rgba(255,255,255,0.6);
    }
    .light-green.active {
        background-color: #00E676;
        box-shadow: 0 0 20px #00E676, inset 0 0 5px rgba(255,255,255,0.6);
    }
    
    /* Custom status indicators */
    .status-indicator {
        display: inline-block;
        width: 10px;
        height: 10px;
        border-radius: 50%;
        margin-right: 8px;
    }
    .status-heavy { background-color: #FF4D4D; box-shadow: 0 0 8px #FF4D4D; }
    .status-high { background-color: #FFAE42; box-shadow: 0 0 8px #FFAE42; }
    .status-normal { background-color: #00E676; box-shadow: 0 0 8px #00E676; }
    .status-low { background-color: #4FACFE; box-shadow: 0 0 8px #4FACFE; }
    
    /* Reasoning logs box */
    .reasoning-box {
        background: #0E1117;
        font-family: 'Courier New', Courier, monospace;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #4FACFE;
        max-height: 250px;
        overflow-y: auto;
        color: #00F2FE;
    }
    </style>
    """, unsafe_allow_html=True)

def main():
    inject_custom_css()
    
    # Initialize session state for chatbot and models
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Sidebar Page Selection
    st.sidebar.markdown("<div style='text-align: center; padding: 10px;'><h2 style='margin:0; background: linear-gradient(135deg, #00F2FE 0%, #4FACFE 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>🚦 Smart Traffic</h2><p style='color:#718096; font-size:0.85rem; margin-top:2px;'>Agentic AI System v1.0</p></div>", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Navigation Menu",
        ["🏠 Home Dashboard", "📊 Dataset Analysis (EDA)", "🔮 Traffic Prediction", "🚦 Signal Optimization", "💬 TrafficGPT Chatbot", "📄 Project Report"]
    )
    
    st.sidebar.markdown("---")
    
    # API key is now loaded entirely from the .env file in the backend
    env_grok_key = os.getenv("GROK_API_KEY", "")
    st.session_state.grok_api_key = env_grok_key if env_grok_key else None
        
    st.sidebar.markdown("<div style='position: fixed; bottom: 10px; padding: 10px; color:#4A5568; font-size:0.75rem;'>Developed for Engineering Portfolio</div>", unsafe_allow_html=True)
    
    # Import and render pages dynamically
    if page == "🏠 Home Dashboard":
        from dashboard.home_page import render_home_page
        render_home_page()
    elif page == "📊 Dataset Analysis (EDA)":
        from dashboard.analysis_page import render_analysis_page
        render_analysis_page()
    elif page == "🔮 Traffic Prediction":
        from dashboard.prediction_page import render_prediction_page
        render_prediction_page()
    elif page == "🚦 Signal Optimization":
        from dashboard.signal_page import render_signal_page
        render_signal_page()
    elif page == "💬 TrafficGPT Chatbot":
        from dashboard.chatbot_page import render_chatbot_page
        render_chatbot_page()
    elif page == "📄 Project Report":
        from dashboard.reports_page import render_reports_page
        render_reports_page()

if __name__ == "__main__":
    main()
