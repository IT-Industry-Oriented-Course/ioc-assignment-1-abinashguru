"""
Healthcare Operations Assistant - Web Interface
"""
import streamlit as st
import os
import src.infrastructure.settings as settings
from src.workflow.engine_builder import initialize_engine
from langchain_core.messages import HumanMessage, AIMessage
from dotenv import load_dotenv

load_dotenv()

# Page setup
st.set_page_config(page_title="Healthcare Operations Assistant", page_icon="🏥", layout="wide")

# Custom styling
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #ffffff;
    }
    
    h1 {
        font-family: 'Helvetica Neue', Arial, sans-serif;
        color: #4da6ff;
        text-align: center;
        padding-bottom: 20px;
        border-bottom: 1px solid #333;
    }
    
    .stChatMessage {
        border-radius: 10px;
        padding: 10px;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar configuration
st.sidebar.header("Configuration")
provider = st.sidebar.selectbox("Provider", ["huggingface", "gemini"], index=0)

if provider == "huggingface":
    access_key = settings.HF_ACCESS_KEY
else:
    access_key = os.environ.get("GOOGLE_API_KEY")

if not access_key:
    st.sidebar.error("Missing API key in .env file")
    st.stop()

simulation_mode = st.sidebar.checkbox("Simulation Mode", value=False, help="If enabled, scheduling will be simulated.")
settings.SIMULATION_MODE = simulation_mode

# Main UI
st.title("🏥 Healthcare Operations Assistant")
st.markdown("""
**Purpose**: Assist medical staff with appointment scheduling and coverage verification.  
**Note**: This assistant does NOT provide medical advice.
""")

# Session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "engine" not in st.session_state or st.session_state.get("current_provider") != provider:
    try:
        st.session_state.engine = initialize_engine(provider, access_key)
        st.session_state.current_provider = provider
        st.success(f"Engine initialized with {provider}!")
    except Exception as e:
        st.error(f"Failed to initialize engine: {e}")
        st.stop()

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Chat input
if prompt := st.chat_input("How can I assist you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    if "engine" in st.session_state:
        with st.chat_message("assistant"):
            with st.spinner("Processing..."):
                try:
                    history = []
                    for msg in st.session_state.messages[:-1]:
                        if msg["role"] == "user":
                            history.append(HumanMessage(content=msg["content"]))
                        elif msg["role"] == "assistant":
                            history.append(AIMessage(content=msg["content"]))

                    response = st.session_state.engine.invoke({
                        "input": prompt,
                        "chat_history": history
                    })
                    output = response['output']
                    st.write(output)
                    st.session_state.messages.append({"role": "assistant", "content": output})
                except Exception as e:
                    st.error(f"Error: {e}")
    else:
        st.error("Engine not initialized. Please check API key.")
