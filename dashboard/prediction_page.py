import streamlit as st
import os
import joblib
from agents.prediction_agent import TrafficPredictionAgent

def render_prediction_page():
    st.markdown('<div class="glowing-title">🔮 Congestion & Volume Forecasting</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Predict future traffic density, volumes, and explore model decisions using Explainable AI</div>', unsafe_allow_html=True)
    
    models_dir = "models"
    metadata_path = os.path.join(models_dir, "model_metadata.joblib")
    
    # Initialize agent
    agent = TrafficPredictionAgent()
    
    # ------------------ MODEL TRAINING SECTION ------------------
    st.subheader("⚙️ Model Management & Training")
    
    col1, col2 = st.columns([1.2, 0.8])
    with col1:
        st.write("Train or retrain the machine learning models. The system will fit Random Forest, XGBoost, Decision Trees, and Linear/Logistic Regression on the historical dataset and automatically select the best performing architecture.")
    with col2:
        if st.button("🔄 Retrain ML Models", use_container_width=True):
            with st.spinner("Executing training pipeline (splitting data, training classifiers and regressors, calculating metrics)..."):
                try:
                    metadata = agent.train_and_evaluate_models()
                    st.success("🎉 Models successfully trained and serialized!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Training failed: {str(e)}")
                    
    # Check if models exist, if not alert user to train
    if not os.path.exists(metadata_path):
        st.info("💡 Models have not been trained yet. Please click the 'Retrain ML Models' button above to generate model binaries and metrics.")
        return
        
    # Load metadata
    metadata = joblib.load(metadata_path)
    
    # ------------------ PERFORMANCE COMPARISON ------------------
    st.markdown("---")
    st.subheader("📊 Model Performance & Selection")
    
    # R2 / RMSE for Regressors
    st.write(f"### 🚗 Traffic Volume Predictor (Best: **{metadata['best_regressor_name']}**)")
    r_cols = st.columns(4)
    reg_results = metadata["regression_results"]
    for idx, (name, metrics) in enumerate(reg_results.items()):
        is_best = name == metadata["best_regressor_name"]
        border = "border: 2px solid #00F2FE;" if is_best else ""
        badge = "⭐ Best Model" if is_best else "Candidate"
        
        with r_cols[idx]:
            st.markdown(f"""
            <div class="glass-card" style="padding: 15px; {border}">
                <span style="font-size: 0.8rem; background: rgba(255,255,255,0.08); padding: 2px 6px; border-radius: 4px; color: #E2E8F0;">{badge}</span>
                <h4 style="margin: 8px 0 4px 0; color: #FFFFFF; font-size: 1.05rem;">{name}</h4>
                <p style="margin: 0; font-size: 0.85rem; color:#A0AEC0;">R² Score: <strong style="color: #00D2C4;">{metrics['R2']:.4f}</strong></p>
                <p style="margin: 0; font-size: 0.85rem; color:#A0AEC0;">RMSE: <strong style="color: #FF5252;">{metrics['RMSE']:.2f}</strong></p>
            </div>
            """, unsafe_allow_html=True)
            
    # F1 / Accuracy for Classifiers
    st.write(f"### 🚦 Congestion Classifier (Best: **{metadata['best_classifier_name']}**)")
    c_cols = st.columns(4)
    clf_results = metadata["classification_results"]
    for idx, (name, metrics) in enumerate(clf_results.items()):
        is_best = name == metadata["best_classifier_name"]
        border = "border: 2px solid #00F2FE;" if is_best else ""
        badge = "⭐ Best Model" if is_best else "Candidate"
        
        with c_cols[idx]:
            st.markdown(f"""
            <div class="glass-card" style="padding: 15px; {border}">
                <span style="font-size: 0.8rem; background: rgba(255,255,255,0.08); padding: 2px 6px; border-radius: 4px; color: #E2E8F0;">{badge}</span>
                <h4 style="margin: 8px 0 4px 0; color: #FFFFFF; font-size: 1.05rem;">{name}</h4>
                <p style="margin: 0; font-size: 0.85rem; color:#A0AEC0;">F1-Score: <strong style="color: #00D2C4;">{metrics['F1-Score']:.4f}</strong></p>
                <p style="margin: 0; font-size: 0.85rem; color:#A0AEC0;">Accuracy: <strong style="color: #00D2C4;">{metrics['Accuracy']:.4f}</strong></p>
            </div>
            """, unsafe_allow_html=True)
            
    # ------------------ FORECAST CALCULATOR ------------------
    st.markdown("---")
    st.subheader("🔮 Run Active Forecasting")
    st.write("Select a future date and time to calculate the predicted traffic state and view explainable factors.")
    
    calc_col1, calc_col2 = st.columns([0.8, 1.2])
    
    with calc_col1:
        f_date = st.slider("Day of the Month", 1, 31, 15)
        f_day = st.selectbox("Day of the Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], index=2)
        f_hour = st.slider("Hour (24-Hour)", 0, 23, 8)
        f_min = st.slider("Minute", 0, 45, 30, step=15)
        
        pred_btn = st.button("🔮 Calculate Forecast", use_container_width=True)
        
    with calc_col2:
        if pred_btn:
            res = agent.predict_traffic(f_hour, f_min, f_date, f_day)
            
            # Predict summary cards
            p_c1, p_c2 = st.columns(2)
            with p_c1:
                st.markdown(f"""
                <div class="glass-card" style="padding: 15px; text-align: center;">
                    <h5 style="margin: 0; color: #718096;">Predicted Volume</h5>
                    <h2 style="margin: 5px 0 0 0; color: #00F2FE;">{round(res['predicted_volume'])}</h2>
                    <p style="margin:0; font-size:0.75rem; color:#A0AEC0;">Vehicles / 15 mins</p>
                </div>
                """, unsafe_allow_html=True)
            with p_c2:
                sit = res['predicted_situation']
                badge_class = "status-low" if sit == "Low" else "status-normal" if sit == "Normal" else "status-high" if sit == "High" else "status-heavy"
                st.markdown(f"""
                <div class="glass-card" style="padding: 15px; text-align: center;">
                    <h5 style="margin: 0; color: #718096;">Predicted Situation</h5>
                    <div style="display:flex; align-items:center; justify-content:center; margin-top:5px;">
                        <div class="status-indicator {badge_class}"></div>
                        <h3 style="margin: 0; color: #FFFFFF;">{sit}</h3>
                    </div>
                    <p style="margin:0; font-size:0.75rem; color:#A0AEC0;">Congestion Level</p>
                </div>
                """, unsafe_allow_html=True)
                
            # Class Probabilities
            if res['situation_probabilities']:
                st.write("**Forecast Probability Confidence:**")
                for situation, prob in res['situation_probabilities'].items():
                    st.write(f"{situation} ({prob*100:.1f}%)")
                    st.progress(prob)
                    
            # XAI Insights
            st.markdown(f"""
            <div style="background:rgba(0, 242, 254, 0.05); border:1px solid rgba(0, 242, 254, 0.15); padding:15px; border-radius:8px; margin-top:15px;">
                {res['explainable_insight']}
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("👈 Enter the time and day details on the left, then click **Calculate Forecast** to view predictive model insights.")
