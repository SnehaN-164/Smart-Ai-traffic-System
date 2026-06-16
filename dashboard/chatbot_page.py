import streamlit as st
from traffic_agent import SmartTrafficOrchestrator
from chatbot.traffic_gpt import TrafficGPT

def render_chatbot_page():
    st.markdown('<div class="glowing-title">💬 TrafficGPT Chatbot Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Interact with the AI Traffic Specialist grounded in historical dataset insights and predictive model outputs</div>', unsafe_allow_html=True)
    
    # Initialize orchestrator and chatbot
    orchestrator = SmartTrafficOrchestrator()
    
    # Check if models trained (chatbot uses prediction agent)
    models_ready = True
    if not os.path.exists("models/best_classifier.joblib"):
        models_ready = False
        
    api_key = st.session_state.get("grok_api_key", None)
    
    chatbot = TrafficGPT(
        analysis_agent=orchestrator.analysis_agent,
        prediction_agent=orchestrator.prediction_agent,
        signal_agent=orchestrator.signal_agent,
        recommendation_agent=orchestrator.recommendation_agent,
        api_key=api_key
    )
    
    # ------------------ LAYOUT ------------------
    chat_col, prompt_col = st.columns([1.1, 0.9])
    
    with chat_col:
        st.subheader("💬 Conversations with TrafficGPT")
        
        if not models_ready:
            st.warning("⚠️ Warning: Prediction models are not trained yet. The chatbot's prediction-based answers will use default historical averages. Go to the 'Traffic Prediction' page to train models.")
            
        # Display chat messages from session state
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                st.chat_message("assistant").write(msg["content"])
                
        # Chat input
        if prompt := st.chat_input("Ask TrafficGPT (e.g. 'What is today's traffic prediction?')"):
            st.chat_message("user").write(prompt)
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Query chatbot
            # Load history into chatbot memory
            chatbot.memory = st.session_state.messages[:-1] # Sync history excluding latest message (which answer_question adds)
            
            with st.spinner("TrafficGPT is thinking..."):
                response = chatbot.answer_question(prompt)
                
            st.chat_message("assistant").write(response)
            # Session state is updated inside chatbot.answer_question, we can sync it back
            st.session_state.messages = chatbot.get_history()
            
        # Button to clear conversation
        if st.session_state.messages:
            st.markdown("<br/>", unsafe_allow_html=True)
            if st.button("🗑️ Clear Chat History", use_container_width=True):
                st.session_state.messages = []
                chatbot.clear_memory()
                st.success("Chat history cleared.")
                st.rerun()
                
    with prompt_col:
        st.subheader("🧠 Prompt Engineering & Memory Setup")
        st.write("Inspect how the AI Agent's system instructions, memory storage, and context retrieval are set up behind the scenes.")
        
        with st.expander("🛠️ System Instructions (System Prompt)", expanded=True):
            st.code(chatbot.system_prompt, language="text")
            
        with st.expander("💾 Conversation Memory Implementation", expanded=False):
            st.write("TrafficGPT implements a linear conversational history array. During active Grok API calls, the history list is appended sequentially to preserve context.")
            st.code("""
# Memory Class Implementation Structure:
class ConversationMemory:
    def __init__(self):
        self.history = [] # list of dicts: {"role": "user"/"assistant", "content": "..."}
        
    def add_message(self, role, content):
        self.history.append({"role": role, "content": content})
        
    def get_messages(self, limit=10):
        # Truncate to save token window
        return self.history[-limit:]
            """, language="python")
            
        with st.expander("📝 Grounded Context (Retrieval Template)", expanded=False):
            st.write("Before sending the query to the LLM, the orchestrator retrieves active statistics and injects them as structured templates:")
            st.code("""
# Active Retrieval Template injected into System:
Here is the latest data context from the dashboard:

Dataset Metrics:
- Average Volume: {avg_volume} vehicles per 15 mins.
- Share: Cars: {car_pct}%, Bikes: {bike_pct}%, Buses: {bus_pct}%, Trucks: {truck_pct}%.
- Peak Hours: {peak_hours_str}
- Congestion Dist: Heavy={heavy_pct}%, High={high_pct}%, Normal={normal_pct}%, Low={low_pct}%

ML Predictions for Typical Workday (Wednesday):
- Morning Peak (08:00): Volume = {pred_vol_m}, Congestion = {pred_sit_m}
- Evening Peak (17:30): Volume = {pred_vol_e}, Congestion = {pred_sit_e}
            """, language="text")
            
        with st.expander("💬 Preset Conversation Examples", expanded=False):
            st.write("Try asking these grounded questions in the chat:")
            st.markdown("""
            *   **Question**: *"What is today's traffic prediction?"*
            *   **Question**: *"Which road is most congested?"*
            *   **Question**: *"Why is congestion increasing?"*
            *   **Question**: *"Suggest traffic improvements."*
            *   **Question**: *"Show peak traffic hours."*
            *   **Question**: *"Which junction requires signal optimization?"*
            """)
            
        # Display current memory buffer size
        st.markdown(f"""
        <div class="glass-card" style="padding: 12px; margin-top: 15px;">
            <span style="color:#718096; font-size: 0.8rem;">Current Active Memory Buffer</span><br/>
            <strong>{len(st.session_state.messages)} Messages</strong> in context window.
        </div>
        """, unsafe_allow_html=True)
        
import os
