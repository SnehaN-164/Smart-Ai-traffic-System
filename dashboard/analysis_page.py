import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from agents.analysis_agent import TrafficAnalysisAgent

def render_analysis_page():
    st.markdown('<div class="glowing-title">📊 Dataset Exploratory Analysis (EDA)</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Exploratory insights and interactive visualisations of the Kaggle Traffic Prediction dataset</div>', unsafe_allow_html=True)
    
    data_path = "data/Traffic.csv"
    
    if not os.path.exists(data_path):
        st.warning("⚠️ Dataset not found. Please run the dataset generator first.")
        if st.button("Generate Traffic Dataset"):
            from data.generate_traffic_data import generate_traffic_dataset
            generate_traffic_dataset(data_path, num_days=30)
            st.rerun()
        return
        
    # Load and cache analysis
    @st.cache_data
    def load_analysis_data(path):
        df = pd.read_csv(path)
        df['Hour'] = df['Time'].apply(lambda x: int(x.split(':')[0]))
        agent = TrafficAnalysisAgent(df)
        return df, agent
        
    df, agent = load_analysis_data(data_path)
    
    # ------------------ INSIGHTS REPORT ------------------
    st.markdown(agent.generate_insights_report(), unsafe_allow_html=True)
    st.markdown("---")
    
    # ------------------ CHART GRID 1: Vehicle Counts & Sharing ------------------
    st.subheader("📈 Vehicle Distribution & Composition")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie Chart: Vehicle Breakdown Shares
        breakdown = agent.get_vehicle_breakdown()
        shares = breakdown['shares']
        
        fig_pie = px.pie(
            names=list(shares.keys()),
            values=list(shares.values()),
            title="Total Vehicle Composition (%)",
            color_discrete_sequence=px.colors.sequential.Teal_r,
            hole=0.4
        )
        fig_pie.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit',
            legend=dict(orientation="h", y=-0.1)
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col2:
        # Bar Chart: Averages of Vehicle counts
        averages = breakdown['averages']
        # Remove "Total" from averages for display
        avg_plot = {k: v for k, v in averages.items() if k != 'Total'}
        
        fig_bar = px.bar(
            x=list(avg_plot.keys()),
            y=list(avg_plot.values()),
            labels={'x': 'Vehicle Type', 'y': 'Average Count per 15-min'},
            title="Average Count per 15-Minute Interval",
            color=list(avg_plot.values()),
            color_continuous_scale=px.colors.sequential.GnBu
        )
        fig_bar.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit',
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_bar, use_container_width=True)
        
    # ------------------ CHART GRID 2: Temporal Patterns ------------------
    st.markdown("---")
    st.subheader("⏱️ Temporal Traffic Trends")
    
    col3, col4 = st.columns(2)
    
    with col3:
        # Hourly Trend line chart
        hourly_df = df.groupby('Hour')['Total'].mean().reset_index()
        fig_hour = px.line(
            hourly_df,
            x='Hour',
            y='Total',
            title="Hourly Volume Profile (Average Traffic)",
            markers=True,
            color_discrete_sequence=['#00F2FE']
        )
        fig_hour.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit',
            xaxis=dict(tickmode='linear', tick0=0, dtick=2),
            yaxis_gridcolor='rgba(255,255,255,0.05)',
            xaxis_gridcolor='rgba(255,255,255,0.05)'
        )
        st.plotly_chart(fig_hour, use_container_width=True)
        
    with col4:
        # Day of the week averages bar chart
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        daily_df = df.groupby('Day of the week')['Total'].mean().reindex(day_order).reset_index()
        
        fig_day = px.bar(
            daily_df,
            x='Day of the week',
            y='Total',
            title="Weekly Traffic Volume Profile (Average)",
            color='Total',
            color_continuous_scale=px.colors.sequential.Agsunset
        )
        fig_day.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit',
            coloraxis_showscale=False
        )
        st.plotly_chart(fig_day, use_container_width=True)
        
    # ------------------ CHART GRID 3: Heatmaps & Correlations ------------------
    st.markdown("---")
    st.subheader("🌡️ Spatio-Temporal Congestion Matrix")
    
    col5, col6 = st.columns(2)
    
    with col5:
        # Congestion Heatmap (Hour vs Day of Week)
        heatmap_data = df.groupby(['Day of the week', 'Hour'])['Total'].mean().unstack().reindex(day_order)
        
        fig_heat = px.imshow(
            heatmap_data,
            labels=dict(x="Hour of Day", y="Day of Week", color="Avg Volume"),
            x=list(heatmap_data.columns),
            y=list(heatmap_data.index),
            title="Congestion Density Heatmap (Hour vs Day)",
            color_continuous_scale="Viridis"
        )
        fig_heat.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit',
            xaxis=dict(tickmode='linear', tick0=0, dtick=2)
        )
        st.plotly_chart(fig_heat, use_container_width=True)
        
    with col6:
        # Correlation Matrix of Vehicles
        corr_cols = ['CarCount', 'BikeCount', 'BusCount', 'TruckCount', 'Total']
        corr_matrix = df[corr_cols].corr()
        
        fig_corr = px.imshow(
            corr_matrix,
            x=corr_cols,
            y=corr_cols,
            title="Vehicle Type Correlation Matrix",
            color_continuous_scale="RdBu",
            zmin=-1, zmax=1,
            text_auto=".2f"
        )
        fig_corr.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font_color='#FFFFFF',
            title_font_family='Outfit'
        )
        st.plotly_chart(fig_corr, use_container_width=True)
        
    # ------------------ RAW DATA VIEWER ------------------
    st.markdown("---")
    st.subheader("📋 Raw Traffic Observations (Junction Sensor Logs)")
    st.write("Displaying the latest 100 rows of traffic logs generated at 15-minute intervals.")
    st.dataframe(df.tail(100), use_container_width=True)
