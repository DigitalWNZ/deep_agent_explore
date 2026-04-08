import streamlit as st
import os
import time
import asyncio
from adk_general_agent import get_agent
from google import adk
from google.genai import types

st.set_page_config(
    page_title="ADK Deep Agent Demo",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Ensure required directories exist
os.makedirs("./workspace", exist_ok=True)
os.makedirs("./skills", exist_ok=True)

st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stChatMessage { border-radius: 15px; padding: 10px; margin-bottom: 10px; }
    .skill-card { background-color: #1a1c24; border: 1px solid #30363d; border-radius: 8px; padding: 10px; margin-bottom: 10px; }
    .skill-name { color: #58a6ff; font-weight: bold; font-size: 1.1em; }
</style>
""", unsafe_allow_html=True)

# --- Session State Initialization ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "current_plan" not in st.session_state:
    st.session_state.current_plan = []

agent = get_agent()
runner = adk.Runner(
    app_name="adk_general_demo",
    agent=agent,
    session_service=adk.sessions.InMemorySessionService(),
    memory_service=adk.memory.InMemoryMemoryService(),
    auto_create_session=True
)

# --- Sidebar ---
with st.sidebar:
    st.title("ADK Agent Context")
    st.divider()
    
    st.subheader("🛠️ Active Skills")
    skills_dir = "./skills"
    if os.path.exists(skills_dir):
        for skill_name in os.listdir(skills_dir):
            if os.path.isdir(os.path.join(skills_dir, skill_name)):
                st.markdown(f"""
                <div class="skill-card">
                    <div class="skill-name">{skill_name}</div>
                </div>
                """, unsafe_allow_html=True)
    
    st.divider()
    st.subheader("📂 Workspace Files")
    files = os.listdir("./workspace") if os.path.exists("./workspace") else []
    if not files:
        st.info("No files in workspace yet.")
    else:
        for f in files:
            st.caption(f"📄 {f}")

# --- Main Pane ---
st.title("🚀 ADK General Deep Agent Orchestrator")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("What would you like the ADK agent to do?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.status("Agent is thinking... ReAct Loop running", expanded=True) as status:
            response_container = [""]
            
            async def process_agent():
                new_msg = types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=prompt)]
                )
                async for event in runner.run_async(user_id="user-1", session_id="session-1", new_message=new_msg):
                    if event.content and event.content.parts:
                        for part in event.content.parts:
                            if part.text:
                                st.markdown(f"**🤖 Thought/Agent:** {part.text}")
                                response_container[0] += part.text
                            if part.function_call:
                                st.markdown(f"**🔧 Action (Tool):** {part.function_call.name}({dict(part.function_call.args)})")
                            if part.function_response:
                                st.caption(f"**📊 Observation:** {part.function_response.response}")

            asyncio.run(process_agent())
            status.update(label="Task Complete!", state="complete", expanded=False)

        st.markdown(response_container[0])
        st.session_state.messages.append({"role": "assistant", "content": response_container[0]})
