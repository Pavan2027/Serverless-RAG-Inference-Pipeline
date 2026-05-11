import streamlit as st
import requests
import uuid
import os

# --- Configuration ---
st.set_page_config(page_title="Enterprise RAG Chatbot", page_icon="🏢", layout="centered")

# Read API URL from env, or prompt the user if missing
API_URL = os.environ.get("API_URL", "")

st.title("🏢 Enterprise RAG Chatbot")
st.markdown("Chat with your private corporate documents. Powered by **Claude 3 Haiku** and **AWS Bedrock**.")

# --- Session Initialization ---
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar for API config if not set
with st.sidebar:
    st.header("Settings")
    if not API_URL:
        api_input = st.text_input("Enter API Gateway URL:", placeholder="https://....execute-api.us-east-1.amazonaws.com/chat")
        if api_input:
            API_URL = api_input
            
    st.markdown(f"**Session ID:** `{st.session_state.session_id[:8]}...`")
    if st.button("Reset Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.rerun()

# --- Chat Interface ---
# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg and msg["sources"]:
            with st.expander("View Sources"):
                for src in msg["sources"]:
                    st.markdown(f"**{src['source']}**\n> {src['content']}")

# Input box
if prompt := st.chat_input("Ask about corporate policies..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    if not API_URL:
        st.error("Please configure the API Gateway URL in the sidebar first.")
        st.stop()

    # Call the backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    API_URL,
                    json={
                        "question": prompt,
                        "session_id": st.session_state.session_id
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    answer = data.get("answer", "No answer provided.")
                    sources = data.get("sources", [])
                    
                    st.markdown(answer)
                    if sources:
                        with st.expander("View Sources"):
                            for src in sources:
                                st.markdown(f"**{src['source']}**\n> {src['content']}")
                                
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "sources": sources
                    })
                else:
                    st.error(f"Error {response.status_code}: {response.text}")
                    
            except Exception as e:
                st.error(f"Failed to connect to backend: {str(e)}")
