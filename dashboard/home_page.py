import streamlit as st
import time
import datetime
from traffic_agent import SmartTrafficOrchestrator

def render_home_page():
    st.markdown('<div class="glowing-title">🚦 Smart Traffic Management AI Agent</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Multi-Agent System for Real-Time Traffic Analysis, Prediction, and Signal Optimization</div>', unsafe_allow_html=True)
    
    # Initialize orchestrator
    orchestrator = SmartTrafficOrchestrator()
    
    # ------------------ TOP METRICS ------------------
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 15px;">
            <h5 style="margin: 0; color: #718096;">Historical Records</h5>
            <h2 style="margin: 5px 0 0 0; color: #00F2FE;">2,880</h2>
            <p style="margin:0; font-size:0.75rem; color: #00E676;">Ready for Analytics</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 15px;">
            <h5 style="margin: 0; color: #718096;">AI Decision Agents</h5>
            <h2 style="margin: 5px 0 0 0; color: #00F2FE;">5 Active</h2>
            <p style="margin:0; font-size:0.75rem; color: #00F2FE;">Connected in Loop</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 15px;">
            <h5 style="margin: 0; color: #718096;">Optimization Models</h5>
            <h2 style="margin: 5px 0 0 0; color: #00F2FE;">4 Compared</h2>
            <p style="margin:0; font-size:0.75rem; color: #FFAE42;">Auto-select Active</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class="glass-card" style="text-align: center; padding: 15px;">
            <h5 style="margin: 0; color: #718096;">Emergency Override</h5>
            <h2 style="margin: 5px 0 0 0; color: #FF4D4D;">IoT Siren</h2>
            <p style="margin:0; font-size:0.75rem; color: #FF4D4D;">Sub-second Priority</p>
        </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # ------------------ MAIN GRID ------------------
    main_col1, main_col2 = st.columns([1.1, 0.9])
    
    with main_col1:
        st.subheader("🤖 Live Agentic Simulation")
        st.write("Control the vehicle counts at a critical 4-lane intersection (Junction Alpha) and simulate the agents' responses in real-time.")
        
        # Simulator inputs
        sim_col1, sim_col2 = st.columns(2)
        with sim_col1:
            car_count = st.slider("🚗 Lane A (Private Cars)", 0, 100, 35)
            bike_count = st.slider("🏍️ Lane B (Two-Wheelers)", 0, 50, 15)
        with sim_col2:
            bus_count = st.slider("🚌 Lane C (Buses)", 0, 30, 8)
            truck_count = st.slider("🚛 Lane D (Commercial Trucks)", 0, 40, 12)
            
        # Emergency status check
        st.subheader("🚨 Emergency Vehicle priority flags")
        e_col1, e_col2, e_col3, e_col4 = st.columns(4)
        with e_col1:
            amb_a = st.checkbox("Ambulance Lane A", value=False)
        with e_col2:
            fire_b = st.checkbox("Fire Truck Lane B", value=False)
        with e_col3:
            pol_c = st.checkbox("Police Lane C", value=False)
        with e_col4:
            amb_d = st.checkbox("Ambulance Lane D", value=False)
            
        # Compile emergency dict
        emergencies = {
            'Lane A': {'ambulance': amb_a, 'fire_truck': False, 'police': False},
            'Lane B': {'ambulance': False, 'fire_truck': fire_b, 'police': False},
            'Lane C': {'ambulance': False, 'fire_truck': False, 'police': pol_c},
            'Lane D': {'ambulance': amb_d, 'fire_truck': False, 'police': False}
        }
        
        # Current time config
        t_col1, t_col2 = st.columns(2)
        with t_col1:
            sim_time = st.time_input("Simulation Time", value=datetime.time(8, 30))
        with t_col2:
            sim_day = st.selectbox("Simulation Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], index=2)
            
        run_btn = st.button("🚀 Execute Agent Decision Loop", use_container_width=True)
        
    with main_col2:
        st.subheader("⚡ Agent Loop Output")
        
        if run_btn:
            # Process state
            lanes = {'Lane A': car_count, 'Lane B': bike_count, 'Lane C': bus_count, 'Lane D': truck_count}
            
            with st.spinner("Agents processing state..."):
                time.sleep(0.5) # Simulate reasoning delay
                
                # Fetch output from orchestrator
                res = orchestrator.process_intersection_state(
                    lanes_dict=lanes,
                    emergency_status=emergencies,
                    hour=sim_time.hour,
                    minute=sim_time.minute,
                    date_num=15,
                    day_of_week=sim_day
                )
                
            # Traffic situation status badge
            sit = res["current_situation"]
            color_class = "status-low" if sit == "Low" else "status-normal" if sit == "Normal" else "status-high" if sit == "High" else "status-heavy"
            
            st.markdown(f"""
            <div class="glass-card" style="padding: 15px;">
                <span style="color:#718096; font-size: 0.9rem;">Current Congestion Level</span>
                <div style="display:flex; align-items:center; margin-top:5px;">
                    <div class="status-indicator {color_class}"></div>
                    <span style="font-size:1.5rem; font-weight:700; color:#FFFFFF;">{sit} ({res['current_volume']} Vehicles)</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Predict situation badge
            pred_sit = res["predicted_situation"]
            if pred_sit:
                pred_class = "status-low" if pred_sit == "Low" else "status-normal" if pred_sit == "Normal" else "status-high" if pred_sit == "High" else "status-heavy"
                st.markdown(f"""
                <div class="glass-card" style="padding: 15px;">
                    <span style="color:#718096; font-size: 0.9rem;">Model Predicted Situation (Next Period)</span>
                    <div style="display:flex; align-items:center; margin-top:5px;">
                        <div class="status-indicator {pred_class}"></div>
                        <span style="font-size:1.2rem; font-weight:700; color:#FFFFFF;">{pred_sit} (Volume: ~{round(res['predicted_volume'])})</span>
                    </div>
                    <p style="margin:5px 0 0 0; font-size:0.8rem; color:#A0AEC0;">{res['explainable_insight']}</p>
                </div>
                """, unsafe_allow_html=True)
                
            # Render Traffic Signal timings
            st.write("**Optimized Signal Timings:**")
            t_cols = st.columns(4)
            for idx, (lane, seconds) in enumerate(res["final_timings"].items()):
                # Determine which light is active. If override is active and this is the priority lane, or if it has the most green seconds
                # Let's say in our simple UI, the lane with the highest timing is green, others are yellow or red.
                # Actually, let's make it intuitive: if the green phase is > 40s it's green, else yellow (15-40s), else red (<15s)
                # Wait, if override is active and lane timing is 60s, it's green, others are red.
                active_light = "red"
                if seconds >= 40: active_light = "green"
                elif 15 <= seconds < 40: active_light = "yellow"
                
                with t_cols[idx]:
                    st.markdown(f"""
                    <div style="display:flex; flex-direction:column; align-items:center;">
                        <span style="font-size:0.85rem; font-weight:600; color:#E2E8F0; margin-bottom:5px;">{lane}</span>
                        <div class="traffic-light-container">
                            <div class="light light-red {'active' if active_light == 'red' else ''}"></div>
                            <div class="light light-yellow {'active' if active_light == 'yellow' else ''}"></div>
                            <div class="light light-green {'active' if active_light == 'green' else ''}"></div>
                        </div>
                        <span style="font-size:1.1rem; font-weight:700; color:#00F2FE; margin-top:8px;">{seconds}s</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
            # Reasoning logs
            st.write("**Agent Reasoning Logs:**")
            logs_html = "<br>".join([f"&gt; {log}" for log in res["reasoning_logs"]])
            st.markdown(f'<div class="reasoning-box">{logs_html}</div>', unsafe_allow_html=True)
            
            # Recommendations
            st.write("**Action Recommendations:**")
            for rec in res["recommendations"]:
                priority_color = "#FF4D4D" if rec["priority"] == "HIGH" else "#FFAE42" if rec["priority"] == "MEDIUM" else "#00E676"
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.02); border-left: 3px solid {priority_color}; padding: 10px; border-radius: 4px; margin-bottom: 8px;">
                    <strong style="color:#00F2FE;">{rec['type']}</strong> <span style="font-size:0.75rem; background:{priority_color}33; color:{priority_color}; padding:2px 6px; border-radius:3px;">{rec['priority']}</span><br/>
                    <span style="font-size:0.85rem; color:#CBD5E0;">{rec['description']}</span><br/>
                    <span style="font-size:0.85rem; color:#A0AEC0;">👉 <i>Action: {rec['action']}</i></span>
                </div>
                """, unsafe_allow_html=True)
                
        else:
            st.info("👈 Set the traffic conditions in the simulation panel and click **Execute Agent Decision Loop** to run the agent pipeline.")
            
    # ------------------ ARCHITECTURE SECTION ------------------
    st.markdown("---")
    st.subheader("🏗️ Multi-Agent System Architecture")
    
    st.write("The Smart Traffic Management system operates as a **coordinated agent network** where specialised agents share state and models to make real-time decisions.")
    
    st.markdown("""
    <div class="glass-card" style="background: rgba(30, 41, 59, 0.25);">
        <div style="display:flex; flex-wrap:wrap; justify-content:space-between; gap:20px; text-align:center;">
            <div style="flex: 1; min-width: 150px; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="font-size:1.5rem;">📊</div>
                <strong style="color:#00F2FE; font-size:0.95rem;">1. Analysis Agent</strong>
                <p style="font-size:0.8rem; color:#A0AEC0; margin:5px 0 0 0;">Ingests sensor logs, calculates density shares & historical peak indices.</p>
            </div>
            <div style="flex: 1; min-width: 150px; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="font-size:1.5rem;">🔮</div>
                <strong style="color:#00F2FE; font-size:0.95rem;">2. Prediction Agent</strong>
                <p style="font-size:0.8rem; color:#A0AEC0; margin:5px 0 0 0;">Queries trained ML model (XGBoost/RF) to forecast volume & grid situation.</p>
            </div>
            <div style="flex: 1; min-width: 150px; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="font-size:1.5rem;">🚦</div>
                <strong style="color:#00F2FE; font-size:0.95rem;">3. Signal Agent</strong>
                <p style="font-size:0.8rem; color:#A0AEC0; margin:5px 0 0 0;">Runs timing optimizer: distributes greens proportionally to vehicle counts.</p>
            </div>
            <div style="flex: 1; min-width: 150px; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="font-size:1.5rem;">🚨</div>
                <strong style="color:#00F2FE; font-size:0.95rem;">4. Emergency Agent</strong>
                <p style="font-size:0.8rem; color:#A0AEC0; margin:5px 0 0 0;">Listens for siren beacons. Overrides timings, holds intersecting lines.</p>
            </div>
            <div style="flex: 1; min-width: 150px; background: rgba(0,0,0,0.2); padding: 15px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.05);">
                <div style="font-size:1.5rem;">📝</div>
                <strong style="color:#00F2FE; font-size:0.95rem;">5. Recommender Agent</strong>
                <p style="font-size:0.8rem; color:#A0AEC0; margin:5px 0 0 0;">Synthesizes outputs to deliver reroutes and dynamic signage advisories.</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
