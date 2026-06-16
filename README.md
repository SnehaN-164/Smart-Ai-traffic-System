# 🚦 Smart Traffic Management AI Agent

An AI-powered urban traffic control system that analyzes traffic patterns, predicts congestion volumes using machine learning, dynamically adjusts signal light timings, handles emergency siren overrides, and provides natural-language assistance via "TrafficGPT".

---

## 📁 Project Directory Structure

```
SmartTrafficAgent/
├── data/
│   ├── generate_traffic_data.py  # Script to generate Kaggle-equivalent dataset
│   └── Traffic.csv              # Ingested dataset (2,880 observations)
├── agents/
│   ├── __init__.py
│   ├── analysis_agent.py        # Telemetry, peak hours, density insights
│   ├── prediction_agent.py      # ML comparison and inference coordinator
│   ├── signal_agent.py          # Dynamic proportional timing optimizer
│   ├── emergency_agent.py       # Instant green path override controller
│   └── recommendation_agent.py  # Advisory and rerouting planner
├── chatbot/
│   ├── __init__.py
│   └── traffic_gpt.py           # Chatbot engine (memory + fallback templates)
├── dashboard/
│   ├── __init__.py
│   ├── home_page.py             # Active simulation dashboard
│   ├── analysis_page.py         # Plotly interactive graphs
│   ├── prediction_page.py       # Model training UI and predictions
│   ├── signal_page.py           # Parameter and lane optimization controls
│   ├── chatbot_page.py          # TrafficGPT bubble UI with configurations
│   └── reports_page.py          # Full report markdown reader and downloader
├── reports/
│   └── project_report.md        # Comprehensive 15-20 page project report
├── models/                      # Trained models (.joblib files)
├── app.py                       # Main Streamlit dashboard entrance
├── requirements.txt             # Python packages
├── README.md                    # Setup and guide
├── train_model.py               # Standalone training CLI script
├── predict.py                   # Standalone inference CLI script
└── traffic_agent.py             # Core system orchestrator
```

---

## ⚡ Tech Stack

*   **Backend & ML Logic**: Python 3.9+
*   **Libraries**: Pandas, NumPy, Scikit-Learn, XGBoost, Plotly, Matplotlib, Seaborn, Joblib, OpenAI (using Grok API)
*   **Web Dashboard**: Streamlit
*   **Models Fitted**: Logistic Regression, Decision Trees, Random Forests, XGBoost

---

## 🚀 Step-by-Step Setup Guide

### 1. Clone or Copy the Project
Ensure you are inside the workspace directory containing the files:
```bash
cd "c:\Users\swapn\OneDrive\Desktop\Smart traffic management"
```

### 2. Install Dependencies
Install the required packages using the Python launcher `py`:
```bash
py -m pip install -r requirements.txt
```

### 3. Generate the Dataset
Create the initial training dataset representing the Kaggle Traffic Prediction logs:
```bash
py data/generate_traffic_data.py
```
This will output a dataset containing 2,880 rows at `data/Traffic.csv`.

---

## 🛠️ Operating the Machine Learning Pipeline

### Model Training
To train the classifiers and regressors, compare their performance metrics, select the best models, and serialize them:
```bash
py train_model.py
```
This script will output:
*   Selected models (e.g. XGBoost for regression, Random Forest for classification)
*   Evaluation comparison logs
*   Model binaries saved under `models/`

### Command Line Predictions
To run traffic forecasting directly from your terminal:
```bash
py predict.py
```
This launches interactive inputs in the command prompt. Alternatively, run with command-line arguments:
```bash
py predict.py --hour 8 --minute 30 --date 15 --day Wednesday
```
This returns the volume forecast, congestion level, probability confidence matrix, and **Explainable AI (XAI) insights** explaining *why* the model made that choice.

---

## 🖥️ Running the Streamlit Dashboard

Launch the primary dashboard to view visualizations, interactive light timers, and the chatbot:
```bash
streamlit run app.py
```
If you are using the `py` launcher:
```bash
py -m streamlit run app.py
```

### Dashboard Page Features:
1.  **🏠 Home Dashboard**: Interactive junction flow simulator where you can input lane load totals and instantly trigger the multi-agent control loop to view green light phases.
2.  **📊 Dataset Analysis (EDA)**: Interactive Plotly visualizers showing volume cycles, weekly profiles, composition percentages, and correlation heatmaps.
3.  **🔮 Traffic Prediction**: retrain models online, examine testing metrics, and query the prediction models using date/time sliders.
4.  **🚦 Signal Optimization**: Set custom controller bounds (min/max green time, cycle times), configure specific vehicle counts per lane, activate siren overrides, and see timings mapped on charts.
5.  **💬 TrafficGPT Chatbot**: Conversation interface with memory. Displays the prompt engineering structure, system instructions, and templates. Uses local rules-based fallbacks offline or Grok API if a key is provided in the sidebar.
6.  **📄 Project Report**: Access and download the publication-grade 15-20 page academic project report.

---

## 🤖 Prompt Engineering & Chatbot Memory

TrafficGPT is configured with a specialized system instruction layout.
*   **System Prompt**: Details the agent's identity as a smart city traffic engineer, enforcing factuality and actionable reasoning.
*   **Memory Buffer**: Retains conversation history using standard sequential lists, appending context dynamically for API calls.
*   **Offline Fallback Mode**: Uses standard string matching and NLP keyword triggers to queries. If no Grok key is supplied, TrafficGPT queries the prediction models and analysis agents locally, guaranteeing **100% offline functionality**.
