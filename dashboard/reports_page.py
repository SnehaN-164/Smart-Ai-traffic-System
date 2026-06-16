import streamlit as st
import os

def render_reports_page():
    st.markdown('<div class="glowing-title">📄 Academic Engineering Report</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">View and download the complete 15-20 page equivalents project report for the Smart Traffic Management AI Agent system</div>', unsafe_allow_html=True)
    
    report_path = "reports/project_report.md"
    
    # Check if report file exists
    if not os.path.exists(report_path):
        st.error(f"[-] Error: Report file not found at '{report_path}'.")
        st.info("Please generate the report file first.")
        return
        
    # Read report contents
    with open(report_path, "r", encoding="utf-8") as f:
        report_content = f.read()
        
    # Download button on top
    st.download_button(
        label="📥 Download Complete Report (.md)",
        data=report_content,
        file_name="Smart_Traffic_Management_AI_Agent_Report.md",
        mime="text/markdown",
        use_container_width=True
    )
    
    st.markdown("---")
    
    # Display the report
    st.write("### 📖 Scrollable Report Document")
    
    # Render inside a neat border
    st.markdown(f"""
    <div style="background: rgba(30, 41, 59, 0.2); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 30px; max-height: 800px; overflow-y: auto;">
        {report_content}
    </div>
    """, unsafe_allow_html=True)
