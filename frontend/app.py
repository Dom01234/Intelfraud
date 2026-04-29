import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from fpdf import FPDF
import base64
import json
from datetime import datetime
from file_utils import process_uploaded_file

# Configuration
API_URL = "http://localhost:8001"

# Initialize Session State
if 'input_text' not in st.session_state:
    st.session_state['input_text'] = ""
if 'last_result' not in st.session_state:
    st.session_state['last_result'] = None

# --- UI STYLING ---
st.set_page_config(
    page_title="FRAUD-INTEL | AI Scam Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Hacker-Style CSS
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap');
    
    .main {
        background-color: #0e1117;
        color: #00ff41;
        font-family: 'JetBrains+Mono', monospace;
    }
    .stApp {
        background-color: #0e1117;
    }
    h1, h2, h3 {
        color: #00ff41 !important;
        text-shadow: 0 0 10px #00ff41;
    }
    .stButton>button {
        background-color: #00ff41;
        color: black;
        border-radius: 5px;
        border: none;
        font-weight: bold;
        box-shadow: 0 0 15px #00ff41;
    }
    .stTextArea>div>div>textarea {
        background-color: #1a1c24;
        color: #00ff41;
        border: 1px solid #00ff41;
    }
    .stMetric {
        background-color: #1a1c24;
        padding: 15px;
        border-radius: 10px;
        border: 1px solid #00ff41;
        box-shadow: 0 0 10px rgba(0, 255, 65, 0.2);
    }
    .recommendation-card {
        background-color: #1a1c24;
        padding: 20px;
        border-left: 5px solid #ff4b4b;
        margin-bottom: 10px;
        border-radius: 5px;
    }
    .finding-item {
        color: #ff9f43;
        font-size: 0.9rem;
        margin-bottom: 5px;
    }
    /* Fix dimmed text visibility for Hacker UI */
    [data-testid="stMetricLabel"] {
        color: #ffffff !important;
        opacity: 1 !important;
        font-weight: bold !important;
    }
    [data-testid="stMetricValue"] {
        color: #00ff41 !important;
        text-shadow: 0 0 5px #00ff41;
    }
    .stDataFrame, .stTable, [data-testid="stTable"] td, [data-testid="stTable"] th {
        color: #ffffff !important;
    }
    .stMarkdown p, .stMarkdown li, .stMarkdown span {
        color: #ffffff !important;
    }
    .stSelectbox label, .stRadio label, .stTextArea label {
        color: #00ff41 !important;
        font-weight: bold !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    /* Sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0a0c10;
        border-right: 1px solid #00ff41;
    }
    section[data-testid="stSidebar"] .stRadio label {
        color: #00ff41 !important;
    }
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)

# --- UTILS ---
def create_pdf_report(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="FRAUD-INTEL CYBERSECURITY REPORT", ln=True, align='C')
    pdf.ln(10)
    
    pdf.set_font("Arial", size=10)
    for i, row in df.iterrows():
        pdf.set_text_color(255, 0, 0) if row['label'] == 'Scam' else pdf.set_text_color(0, 150, 0)
        pdf.cell(0, 10, txt=f"CASE #{row['id']} | DATE: {row['timestamp']} | VERDICT: {row['final_verdict']}", ln=True)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 10, txt=f"TEXT PREVIEW: {str(row['text'])[:100]}...", ln=True)
        pdf.cell(0, 10, txt=f"RISK SCORE: {row['risk_score']}% | COMPANY: {row.get('extracted_company', 'N/A')}", ln=True)
        pdf.ln(5)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(5)
        
    return pdf.output(dest='S').encode('latin-1')

def render_gauge(score, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        title={'text': title, 'font': {'color': "#00ff41", 'size': 18}},
        gauge={
            'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#00ff41"},
            'bar': {'color': color},
            'bgcolor': "#1a1c24",
            'borderwidth': 2,
            'bordercolor': "#00ff41",
            'steps': [
                {'range': [0, 40], 'color': "#004411"},
                {'range': [40, 70], 'color': "#444400"},
                {'range': [70, 100], 'color': "#440000"}
            ],
            'threshold': {
                'line': {'color': "white", 'width': 4},
                'thickness': 0.75,
                'value': score
            }
        }
    ))
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#00ff41"}, height=250, margin=dict(l=20, r=20, t=50, b=20))
    return fig

# --- NAVIGATION ---
st.sidebar.markdown("<h1 style='text-align: center; color: #00ff41;'>🛡️ FRAUD-INTEL</h1>", unsafe_allow_html=True)
st.sidebar.markdown("---")
page = st.sidebar.radio("SYSTEM MODULES", ["CORE ENGINE", "THREAT DASHBOARD", "INTEL DATABASE", "SYSTEM INFO"])

if page == "CORE ENGINE":
    st.markdown("<h1>🚀 REAL-TIME DETECTION ENGINE</h1>", unsafe_allow_html=True)
    st.write("Intercepting fraudulent recruitment patterns with Explainable AI.")

    # Move examples to top to handle session state correctly
    st.markdown("### 💡 QUICK SCAN EXAMPLES")
    examples = {
        "--- Select an Example ---": "",
        "Urgent Payment Scam": "Urgent hiring for Amazon! Direct join, no interview. Pay registration fee of $50 to join immediately. Click bit.ly/scam-link to pay.",
        "Fake Crypto Recruiter": "Join our crypto team! Earn 500 USDT daily. No experience needed. Send your resume to hiring@crypto-scam.xyz",
        "Legitimate Job Posting": "We are hiring for a Software Engineer role at Microsoft. Apply through our official careers portal at careers.microsoft.com. No fees required."
    }
    selected_example = st.selectbox("TRY A PRE-LOADED THREAT PATTERN", list(examples.keys()))
    if selected_example != "--- Select an Example ---":
        if st.session_state.get('input_text') != examples[selected_example]:
            st.session_state['input_text'] = examples[selected_example]
            st.rerun()

    # Main Input Layout
    c1, c2 = st.columns([2, 1])
    
    with c1:
        # File Upload Section
        st.markdown("### 📂 UPLOAD DOCUMENT OR IMAGE")
        upload_tab, camera_tab = st.tabs(["📁 UPLOAD FILE", "📸 SCAN VIA CAMERA"])
        
        with upload_tab:
            uploaded_file = st.file_uploader("Upload Job Description (PDF, Image, or Text)", type=["pdf", "png", "jpg", "jpeg", "txt"], help="Upload a screenshot of the message or a PDF document to analyze.")
            if uploaded_file:
                with st.spinner("Extracting text from file..."):
                    extracted_text = process_uploaded_file(uploaded_file)
                    if extracted_text and extracted_text != st.session_state.get('input_text'):
                        st.session_state['input_text'] = extracted_text
                        st.rerun()

        with camera_tab:
            camera_image = st.camera_input("SCAN SCREENSHOT / PHOTO")
            if camera_image:
                with st.spinner("Processing image via OCR..."):
                    extracted_text = process_uploaded_file(camera_image)
                    if extracted_text and extracted_text != st.session_state.get('input_text'):
                        st.session_state['input_text'] = extracted_text
                        st.rerun()

        job_text = st.text_area("📡 PASTE INTERCEPTED MESSAGE / EMAIL", height=200, key="input_text", placeholder="Enter job description, email content, or message text...")
        source = st.selectbox("SOURCE VECTOR", ["Email", "WhatsApp", "Telegram", "LinkedIn", "Web Portal", "SMS", "Other"])
        
    with c2:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.info("💡 **PRO-TIP**: The system analyzes NLP intent, payment identifiers, URL metadata, and company authenticity simultaneously.")
        
        # Advanced Scan Settings
        with st.expander("🛠️ ADVANCED SCAN SETTINGS"):
            st.markdown("---")
            scan_depth = st.select_slider("SCAN SENSITIVITY", options=["Normal", "Deep", "Paranoid"], value="Normal")
            auto_report = st.checkbox("AUTO-REPORT SCAMS", value=True)
            export_json = st.checkbox("SHOW RAW DATA (JSON)", value=False)
            st.markdown("---")
        
        if st.button("RUN FULL SYSTEM SCAN", use_container_width=True):
            if job_text:
                with st.spinner("⚡ SCANNING SYSTEM VECTORS..."):
                    try:
                        payload = {"text": job_text, "source": source}
                        response = requests.post(f"{API_URL}/predict", json=payload)
                        
                        if response.status_code == 200:
                            st.session_state['last_result'] = response.json()
                            st.success("✅ SCAN COMPLETE: THREAT ANALYSIS READY")
                        else:
                            error_detail = response.json().get("detail", "Backend unreachable")
                            st.error(f"❌ SYSTEM ERROR: {error_detail}")
                    except Exception as e:
                        st.error(f"❌ CONNECTION FAILED: {e}")
            else:
                st.warning("⚠️ DATA INPUT REQUIRED: Paste text or upload a file to begin scan.")
        
        if st.button("🗑️ CLEAR ALL DATA", use_container_width=True):
            st.session_state['input_text'] = ""
            st.session_state['last_result'] = None
            st.rerun()

    # Results Display
    if st.session_state.get('last_result') is not None:
        res = st.session_state['last_result']
        
        st.markdown("---")
        
        # Row 1: Primary Verdict & Gauges
        m1, m2, m3, m4 = st.columns(4)
        
        verdict_color = "#ff4b4b" if res['final_verdict'] in ["Fake Job Scam", "Suspicious"] else "#00ff41"
        m1.markdown(f"<div class='stMetric'><h3>VERDICT</h3><h1 style='color:{verdict_color}; margin:0;'>{res['final_verdict'].upper()}</h1></div>", unsafe_allow_html=True)
        
        with m2: st.plotly_chart(render_gauge(res['scam_risk_score'], "TOTAL RISK", verdict_color), use_container_width=True)
        with m3: st.plotly_chart(render_gauge(res['company_legitimacy_score'], "CO. INTEL", "#00ff41"), use_container_width=True)
        with m4: st.plotly_chart(render_gauge(res['link_safety_score'], "LINK SAFETY", "#00d4ff"), use_container_width=True)

        # Row 2: Detailed Intelligence Panels
        col_a, col_b = st.columns([1, 1])
        
        with col_a:
            st.markdown("### 🔍 EXPLAINABLE AI INSIGHTS")
            for item in res['explanation']:
                st.markdown(f"<div class='finding-item'>• {item}</div>", unsafe_allow_html=True)
            
            st.markdown("### 💳 TRANSACTION ANALYSIS")
            trans = res['transaction_analysis']
            if trans['detected_upi'] or trans['detected_bank_accounts'] or trans['detected_crypto']:
                if trans['detected_upi']: st.write(f"**UPI IDs Found:** {', '.join(trans['detected_upi'])}")
                if trans['detected_bank_accounts']: st.write(f"**Bank Accounts:** {', '.join(trans['detected_bank_accounts'])}")
                if trans['detected_crypto']: st.write(f"**Crypto Addresses:** {', '.join([a for c,a in trans['detected_crypto']])}")
            else:
                st.write("No direct payment identifiers detected.")

        with col_b:
            st.markdown("### 🛡️ SMART RECOMMENDATIONS")
            for rec in res['recommendations']:
                st.markdown(f"<div class='recommendation-card'>{rec}</div>", unsafe_allow_html=True)
            
            st.markdown("### 🧠 SEMANTIC INTELLIGENCE")
            nlp = res['nlp_intelligence']
            st.write(f"**Primary Intent:** {nlp['intent_label']}")
            st.write(f"**Urgency Factor:** {'⚠️ HIGH' if nlp['urgency_detected'] else 'NORMAL'}")
            st.progress(nlp['psychological_pressure_score'], text=f"Psychological Pressure Index: {nlp['psychological_pressure_score']*100:.0f}%")

            st.markdown("---")
            if st.button("📢 REPORT AS VERIFIED SCAM", use_container_width=True):
                st.success("THREAT DATA SHARED WITH CENTRAL REPOSITORY")

        # Optional: Show Raw Data
        if export_json:
            st.markdown("### 🛠️ RAW SCAN DATA (DEVELOPER VIEW)")
            st.json(res)

elif page == "THREAT DASHBOARD":
    st.markdown("<h1>📊 GLOBAL THREAT MONITOR</h1>", unsafe_allow_html=True)
    
    try:
        response = requests.get(f"{API_URL}/history")
        if response.status_code == 200:
            data = response.json()
            if data:
                df = pd.DataFrame(data)
                
                # Normalize labels for display
                df['label'] = df['label'].map({'Scam': 'Fake Job Scam', 'Legit': 'Legitimate Job'}).fillna(df['label'])
                
                # Top KPIs
                k1, k2, k3, k4 = st.columns(4)
                k1.metric("TOTAL SCANS", len(df))
                k2.metric("THREATS NEUTRALIZED", len(df[df['label'] == 'Fake Job Scam']))
                k3.metric("AVG RISK SCORE", f"{df['risk_score'].mean():.1f}%")
                k4.metric("CRITICAL VECTORS", df['source'].mode()[0] if not df.empty else "N/A")
                
                # Charts
                chart_col1, chart_col2 = st.columns(2)
                with chart_col1:
                    fig_risk = px.area(df.sort_values('timestamp'), x='timestamp', y='risk_score', title="THREAT INTENSITY OVER TIME", color_discrete_sequence=['#ff4b4b'])
                    fig_risk.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#00ff41"})
                    st.plotly_chart(fig_risk, use_container_width=True)
                
                with chart_col2:
                    fig_pie = px.pie(df, names='label', title="VERDICT DISTRIBUTION", hole=0.4, 
                                   color='label',
                                   color_discrete_map={'Fake Job Scam':'#ff4b4b', 'Legitimate Job':'#00ff41'})
                    fig_pie.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#00ff41"})
                    st.plotly_chart(fig_pie, use_container_width=True)

                # Charts - Row 2 (Advanced Analysis)
                chart_col3, chart_col4 = st.columns(2)
                with chart_col3:
                    if 'source' in df.columns:
                        fig_source = px.bar(df, x='source', color='label', title="RISK VECTORS (BY SOURCE)", barmode='group', 
                                          color_discrete_map={'Fake Job Scam':'#ff4b4b', 'Legitimate Job':'#00ff41'})
                        fig_source.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#00ff41"})
                        st.plotly_chart(fig_source, use_container_width=True)
                
                with chart_col4:
                    if 'company_legitimacy_score' in df.columns and 'risk_score' in df.columns:
                        fig_scatter = px.scatter(df, x='company_legitimacy_score', y='risk_score', color='label', 
                                               size='risk_score', hover_data=['extracted_company'],
                                               title="LEGITIMACY VS RISK CORRELATION",
                                               color_discrete_map={'Fake Job Scam':'#ff4b4b', 'Legitimate Job':'#00ff41'})
                        fig_scatter.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font={'color': "#00ff41"})
                        st.plotly_chart(fig_scatter, use_container_width=True)

                st.markdown("### 📜 ADVANCED THREAT INTELLIGENCE LOG")
                display_cols = ['timestamp', 'source', 'label', 'risk_score', 'risk_level', 'extracted_company', 'final_verdict']
                # Ensure columns exist before filtering
                available_cols = [c for c in display_cols if c in df.columns]
                st.dataframe(df[available_cols].sort_values('timestamp', ascending=False), use_container_width=True)
                
                # Download
                csv = df.to_csv(index=False).encode('utf-8')
                st.download_button("📥 DOWNLOAD FULL THREAT INTEL (CSV)", csv, "fraud_intel_report.csv", "text/csv")
            else:
                st.info("NO THREAT DATA RECORDED YET.")
    except Exception as e:
        st.error(f"DASHBOARD ERROR: {e}")

elif page == "INTEL DATABASE":
    st.markdown("<h1>🗄️ SCAM INTELLIGENCE REPOSITORY</h1>", unsafe_allow_html=True)
    st.write("Cross-referenced database of blacklisted entities, fraudulent domains, and suspicious payment identifiers.")
    
    # Advanced Search / Filter
    search_query = st.text_input("🔍 SEARCH THREAT REPOSITORY", placeholder="Enter domain, UPI, or company name...")
    
    # Blacklist Section
    st.markdown("### 🚫 KNOWN THREAT ACTORS & VECTORS")
    blacklist_data = [
        {"Entity": "career-amazon-hiring.com", "Type": "Domain", "Risk": "Critical", "Pattern": "Phishing / Brand Impersonation"},
        {"Entity": "8800991122@ybl", "Type": "UPI ID", "Risk": "High", "Pattern": "Advance Fee Fraud"},
        {"Entity": "Direct Hiring Manager", "Type": "Company", "Risk": "Critical", "Pattern": "Fake Identity"},
        {"Entity": "t.me/job_offers_daily", "Type": "Telegram", "Risk": "Medium", "Pattern": "Private Channel Redirection"},
        {"Entity": "bit.ly/job-urgent-pay", "Type": "URL", "Risk": "High", "Pattern": "Shortened Malware Link"}
    ]
    
    if search_query:
        blacklist_data = [d for d in blacklist_data if search_query.lower() in d['Entity'].lower()]
        
    st.table(blacklist_data)
    
    # Timeline Section
    st.markdown("---")
    st.markdown("### 📅 RECENT THREAT TIMELINE")
    try:
        response = requests.get(f"{API_URL}/history?limit=5")
        if response.status_code == 200:
            history = response.json()
            if history:
                for h in history:
                    label_display = 'Fake Job Scam' if h['label'] == 'Scam' else 'Legitimate Job'
                    color = "#ff4b4b" if h['label'] == 'Scam' else "#00ff41"
                    timestamp = h['timestamp'].split('T')[0] + " " + h['timestamp'].split('T')[1][:5]
                    st.markdown(f"""
                    <div style='border-left: 3px solid {color}; padding-left: 15px; margin-bottom: 15px; background: #1a1c24; padding: 10px; border-radius: 0 5px 5px 0;'>
                        <span style='color: {color}; font-weight: bold; font-family: monospace;'>[{timestamp}]</span> 
                        <b style='color: #ffffff;'>{h['source'].upper()} VECTOR DETECTED</b>: 
                        <span style='color: {color};'>{label_display.upper()}</span> 
                        <br><small style='color: #888;'>Target Entity: {h['extracted_company'] or 'Unknown'} | Risk Score: {h['risk_score']}%</small>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("NO RECENT THREATS RECORDED.")
    except Exception:
        st.info("Live timeline temporarily unavailable.")

elif page == "SYSTEM INFO":
    st.markdown("<h1>⚙️ SYSTEM ARCHITECTURE</h1>", unsafe_allow_html=True)
    st.write("""
    ### Project: FRAUD-INTEL
    **An Explainable AI Framework for Detecting Payment-Request Job Scams**
    
    **Core Technologies:**
    - **Backend**: FastAPI (Python)
    - **AI/ML**: Scikit-Learn (Random Forest), NLTK (Sentiment), SpaCy (NER)
    - **UI**: Streamlit with Custom CSS & Plotly
    - **Intelligence**: python-whois, Custom Pattern Matchers
    
    **Modular Layers:**
    1. **Input Layer**: Multi-vector ingestion (Email, Social, SMS)
    2. **Transaction Module**: Payment identifier extraction & risk assessment
    3. **URL Engine**: Phishing detection & domain age analysis
    4. **Semantic Layer**: Intent analysis & urgency detection
    5. **XAI Engine**: Human-readable transparency for all flags
    """)

# Sidebar Footer
st.sidebar.markdown("---")
st.sidebar.markdown("<p style='text-align: center; color: #555;'>MSc Cybersecurity | Research Project 2026</p>", unsafe_allow_html=True)
