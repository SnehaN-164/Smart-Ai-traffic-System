import streamlit as st
import plotly.express as px
from traffic_agent import SmartTrafficOrchestrator

def render_signal_page():
    st.markdown('<div class="glowing-title">🚦 Adaptive Signal Control Optimization</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Dynamic traffic light timing calculator with real-time lane load balancing and emergency priority overrides</div>', unsafe_allow_html=True)
    
    # Initialize orchestrator
    orchestrator = SmartTrafficOrchestrator()
    
    # ------------------ CONFIGURATION PARAMETERS ------------------
    st.subheader("⚙️ Signal Controller Parameters")
    
    col_p1, col_p2, col_p3 = st.columns(3)
    with col_p1:
        min_green = st.number_input("Minimum Safe Green Phase (seconds)", min_value=5, max_value=30, value=10, step=1, help="Guarantees pedestrian crossing and prevents starving lanes with very low volume.")
    with col_p2:
        max_green = st.number_input("Maximum Cap Green Phase (seconds)", min_value=30, max_value=90, value=60, step=5, help="Prevents high volume lanes from holding the green light indefinitely.")
    with col_p3:
        total_cycle = st.number_input("Total Junction Cycle Time (seconds)", min_value=60, max_value=240, value=120, step=10, help="Target sum of green phases for a full junction sequence.")
        
    st.markdown("---")
    
    # ------------------ INPUT GRID: VEHICLE DENSITIES ------------------
    st.subheader("🚗 Lane Inflow Concentrations")
    st.write("Configure the number of active vehicles queued in each lane approaching the intersection.")
    
    # Granular counts for each lane
    lanes_data = {}
    emergencies = {}
    
    lane_cols = st.columns(4)
    lane_names = ['Lane A', 'Lane B', 'Lane C', 'Lane D']
    
    for idx, name in enumerate(lane_names):
        with lane_cols[idx]:
            st.markdown(f"#### 📍 {name}")
            
            # Select vehicle types
            cars = st.slider(f"Cars - {name}", 0, 80, 20 + idx*5, key=f"c_{name}")
            bikes = st.slider(f"Bikes - {name}", 0, 40, 10 + idx*2, key=f"bi_{name}")
            buses = st.slider(f"Buses - {name}", 0, 20, 2 + idx, key=f"bu_{name}")
            trucks = st.slider(f"Trucks - {name}", 0, 30, 4 + idx*2, key=f"tr_{name}")
            
            # Total sum for this lane
            total_lane_v = cars + bikes + buses + trucks
            lanes_data[name] = total_lane_v
            
            st.markdown(f"**Total Vehicles: {total_lane_v}**")
            st.markdown("---")
            
            # Emergency toggles
            st.write("Emergency Siren:")
            amb = st.checkbox("Ambulance", key=f"amb_{name}")
            fire = st.checkbox("Fire Truck", key=f"fire_{name}")
            police = st.checkbox("Police Car", key=f"pol_{name}")
            
            emergencies[name] = {
                'ambulance': amb,
                'fire_truck': fire,
                'police': police
            }
            
    # Calculate button
    calc_opt = st.button("🚦 Compute Optimized Signal Matrices", use_container_width=True)
    
    # ------------------ RESULTS SECTION ------------------
    if calc_opt:
        st.markdown("---")
        st.subheader("⚡ Signal Matrices Computation")
        
        # Calculate standard timings first
        signal_res = orchestrator.signal_agent.calculate_signal_timings(
            lanes_data, 
            min_green=min_green, 
            max_green=max_green, 
            total_cycle=total_cycle
        )
        
        # Check and override
        override_res = orchestrator.emergency_agent.check_and_override(
            standard_timings=signal_res["timings"],
            emergency_status=emergencies,
            total_cycle=total_cycle
        )
        
        final_timings = override_res["timings"]
        logs = override_res["logs"] if override_res["override_active"] else signal_res["logs"]
        override_active = override_res["override_active"]
        
        col_res1, col_res2 = st.columns([1.1, 0.9])
        
        with col_res1:
            st.write("### ⏱️ Signal Phase Time Allocations")
            
            # Draw chart of signal timings
            fig = px.bar(
                x=list(final_timings.keys()),
                y=list(final_timings.values()),
                labels={'x': 'Lane ID', 'y': 'Green Light Duration (s)'},
                title="Calculated Green Phase Duration",
                color=list(final_timings.values()),
                color_continuous_scale="Viridis",
                text_auto=True
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font_color='#FFFFFF',
                title_font_family='Outfit',
                coloraxis_showscale=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show reasoning logs
            st.write("### 📝 Agent Reasoning Details")
            logs_html = "<br>".join([f"&gt; {log}" for log in logs])
            st.markdown(f'<div class="reasoning-box" style="max-height: 300px;">{logs_html}</div>', unsafe_allow_html=True)
            
        with col_res2:
            if override_active:
                st.markdown(f"""
                <div style="border: 2px solid #FF4D4D; background: rgba(255, 77, 77, 0.05); padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                    <h3 style="color:#FF4D4D; margin-top:0;">🚨 Emergency Active Override</h3>
                    <p style="color:#E2E8F0; font-size:0.9rem;">An emergency vehicle was detected. The standard signal schedule has been immediately overridden to grant full priority clearance path.</p>
                </div>
                """, unsafe_allow_html=True)
                st.markdown(override_res["plan"])
            else:
                st.markdown("""
                <div style="border: 2px solid #00E676; background: rgba(0, 230, 118, 0.05); padding: 20px; border-radius: 12px; margin-bottom: 20px;">
                    <h3 style="color:#00E676; margin-top:0;">✅ Standard Signal Flow</h3>
                    <p style="color:#E2E8F0; font-size:0.9rem;">No emergency sirens detected. The Junction Controller is running the adaptive proportional count balancing algorithm.</p>
                </div>
                """, unsafe_allow_html=True)
                
            # Recommendations
            st.write("### 💡 Recommended Actions")
            current_volume = sum(lanes_data.values())
            # Simple threshold mapped situation
            score = sum(lanes_data[l]*(1.0 if l=='Lane A' else 0.4 if l=='Lane B' else 3.2 if l=='Lane C' else 2.8) for l in lane_names)
            sit = "Low" if score < 40 else "Normal" if score < 100 else "High" if score < 180 else "Heavy"
            
            recs = orchestrator.recommendation_agent.generate_recommendations(
                current_volume=current_volume,
                current_situation=sit,
                hour=12
            )
            for rec in recs:
                priority_color = "#FF4D4D" if rec["priority"] == "HIGH" else "#FFAE42" if rec["priority"] == "MEDIUM" else "#00E676"
                st.markdown(f"""
                <div style="background:rgba(255,255,255,0.02); border-left: 3px solid {priority_color}; padding: 10px; border-radius: 4px; margin-bottom: 8px;">
                    <strong style="color:#00F2FE;">{rec['type']}</strong><br/>
                    <span style="font-size:0.85rem; color:#CBD5E0;">{rec['description']}</span><br/>
                    <span style="font-size:0.85rem; color:#A0AEC0;">👉 <i>Action: {rec['action']}</i></span>
                </div>
                """, unsafe_allow_html=True)
                
    else:
        st.info("👈 Set the lane vehicles counts and emergency triggers above, then click **Compute Optimized Signal Matrices** to run calculations.")
