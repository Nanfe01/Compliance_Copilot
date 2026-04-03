"""
Streamlit Frontend for AI Compliance & Security Copilot
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from openai import AzureOpenAI
from datetime import datetime
import json
import os
from dotenv import load_dotenv

# Import agents and orchestrator
from orchestrator.compliance_orchestrator import ComplianceOrchestrator
from config import AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_API_VERSION

# Page configuration
st.set_page_config(
    page_title="AI Compliance Copilot",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
    }
    .risk-high {
        background-color: #fee2e2;
        border-left: 4px solid #dc2626;
        padding: 1rem;
        border-radius: 8px;
    }
    .risk-medium {
        background-color: #fed7aa;
        border-left: 4px solid #f97316;
        padding: 1rem;
        border-radius: 8px;
    }
    .risk-low {
        background-color: #d1fae5;
        border-left: 4px solid #10b981;
        padding: 1rem;
        border-radius: 8px;
    }
    .recommendation-card {
        background-color: #f3f4f6;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
        border-left: 3px solid #667eea;
    }
    .stat-card {
        background-color: white;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
    .footer {
        text-align: center;
        padding: 2rem;
        color: #6b7280;
        font-size: 0.875rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'results' not in st.session_state:
    st.session_state.results = None
if 'orchestrator' not in st.session_state:
    st.session_state.orchestrator = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []


def init_azure_client():
    """Initialize Azure OpenAI client"""
    try:
        client = AzureOpenAI(
            azure_endpoint=AZURE_OPENAI_ENDPOINT,
            api_key=AZURE_OPENAI_KEY,
            api_version=AZURE_OPENAI_API_VERSION
        )
        return client
    except Exception as e:
        st.error(f"Failed to connect to Azure OpenAI: {str(e)}")
        return None


def run_analysis(user_input):
    """Run the multi-agent analysis"""
    with st.spinner("🤖 Running multi-agent analysis..."):
        # Initialize orchestrator if not already
        if st.session_state.orchestrator is None:
            client = init_azure_client()
            if client is None:
                return None
            st.session_state.orchestrator = ComplianceOrchestrator(client)
        
        # Run pipeline
        results = st.session_state.orchestrator.run_sequential_pipeline(user_input)
        
        # Generate outputs
        st.session_state.orchestrator.generate_outputs()
        
        return results


def display_risk_score(score, level):
    """Display risk score with appropriate styling"""
    if level == "High":
        st.markdown(f'<div class="risk-high">', unsafe_allow_html=True)
        st.metric("⚠️ Risk Score", f"{score}/100", delta="High Risk", delta_color="inverse")
        st.markdown("</div>", unsafe_allow_html=True)
    elif level == "Medium":
        st.markdown(f'<div class="risk-medium">', unsafe_allow_html=True)
        st.metric("📊 Risk Score", f"{score}/100", delta="Medium Risk", delta_color="off")
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="risk-low">', unsafe_allow_html=True)
        st.metric("✅ Risk Score", f"{score}/100", delta="Low Risk", delta_color="normal")
        st.markdown("</div>", unsafe_allow_html=True)


def main():
    # Header
    st.markdown("""
    <div class="main-header">
        <h1 style="color: white; margin: 0;">🛡️ AI Compliance & Security Copilot</h1>
        <p style="color: #e0e7ff; margin-top: 0.5rem;">Your friendly guide to building compliant software</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/shield.png", width=80)
        st.markdown("### About")
        st.markdown("""
        This AI-powered copilot helps you understand:
        - **Which laws apply** to your project (NDPR, GDPR, etc.)
        - **What risks** you need to address
        - **How to implement** security measures
        
        Powered by real breach data and compliance enforcement records.
        """)
        
        st.markdown("---")
        st.markdown("### 📊 Dataset Stats")
        
        # Load dataset stats
        try:
            breach_df = pd.read_csv("data/Data_Breaches.csv")
            fines_df = pd.read_csv("data/all_fines.csv")
            st.metric("Breach Records", f"{len(breach_df):,}")
            st.metric("Fine Records", f"{len(fines_df):,}")
        except:
            st.info("Datasets loaded successfully")
        
        st.markdown("---")
        st.markdown("### 🎯 Supported Frameworks")
        st.markdown("""
        - 🇳🇬 **NDPR** (Nigeria)
        - 🇪🇺 **GDPR** (Europe)
        - 💳 **PCI DSS** (Payments)
        - 🏥 **HIPAA** (Healthcare)
        - 🇺🇸 **CCPA** (California)
        """)
    
    # Main content area - Two columns
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown("### 📝 Project Information")
        
        with st.form("project_form"):
            description = st.text_area(
                "What are you building?",
                placeholder="e.g., A student chatbot that helps with homework",
                help="Describe your project in simple terms"
            )
            
            industry = st.selectbox(
                "Industry",
                ["Technology", "Healthcare", "Finance", "Education", 
                 "E-commerce", "Retail", "SaaS", "Other"]
            )
            
            data_types = st.multiselect(
                "What data do you collect?",
                ["email", "phone", "address", "payment_info", 
                 "passwords", "health_records", "user_messages", "api_keys"],
                help="Select all types of personal data your app collects"
            )
            
            audience = st.multiselect(
                "Where are your users located?",
                ["Nigeria", "EU", "US", "UK", "Canada", "Global", "Other"],
                default=["Nigeria"]
            )
            
            location = st.selectbox(
                "Where is your business based?",
                ["Nigeria", "EU", "US", "UK", "Canada", "Other"]
            )
            
            has_security = st.checkbox("I have already implemented some security measures")
            security_measures = []
            if has_security:
                security_measures = st.multiselect(
                    "What measures?",
                    ["encryption", "consent_mechanism", "privacy_policy", 
                     "access_control", "regular_audits", "tokenization"]
                )
            
            submitted = st.form_submit_button("🚀 Analyze My Project", use_container_width=True)
    
    with col2:
        if not st.session_state.analysis_complete:
            st.markdown("### 💡 Quick Tips")
            st.info("""
            **Before you analyze:**
            
            1. Be honest about what data you collect
            2. Think about where your users live
            3. Don't worry if you haven't implemented security yet
            4. This analysis is private and confidential
            
            The AI will analyze real breach data to give you personalized recommendations.
            """)
            
            # Show example
            with st.expander("📖 See example"):
                st.markdown("""
                **Example Project:**
                - **Description:** A fitness tracking app for Nigerian users
                - **Industry:** Healthcare
                - **Data:** email, health_records, payment_info
                - **Users:** Nigeria
                
                **What you'll get:**
                - NDPR compliance requirements
                - Risk score based on real breaches
                - Specific code-level recommendations
                """)
        else:
            # Display results
            results = st.session_state.results
            report = results.get('report', {})
            
            # Risk score
            display_risk_score(report.get('risk_score', 50), report.get('risk_level', 'Medium'))
            
            # Summary
            st.markdown("### 📋 Executive Summary")
            st.markdown(report.get('conversational_summary', 'Analysis complete'))
            
            # Frameworks
            frameworks = report.get('applicable_frameworks', [])
            if frameworks:
                st.markdown("### ⚖️ Applicable Laws")
                cols = st.columns(len(frameworks))
                for i, fw in enumerate(frameworks):
                    with cols[i]:
                        st.markdown(f"**📜 {fw}**")
            
            # Real fines
            real_fines = report.get('real_fines', [])
            if real_fines:
                with st.expander("💰 Real Fines (Learn from others)"):
                    for fine in real_fines:
                        st.markdown(f"**{fine.get('company', 'Unknown')}**")
                        st.caption(f"Fine: {fine.get('fine', 'Unknown')} | Violation: {fine.get('violation', '')}")
                        st.markdown("---")
    
    # Results section (shown after analysis)
    if st.session_state.analysis_complete and st.session_state.results:
        st.markdown("---")
        
        # Recommendations
        st.markdown("### ✅ Actionable Recommendations")
        recommendations = st.session_state.results.get('report', {}).get('recommendations', [])
        
        for i, rec in enumerate(recommendations):
            priority = rec.get('priority', 'Medium')
            if priority == "Critical":
                icon = "🔴"
            elif priority == "High":
                icon = "🟠"
            else:
                icon = "🟡"
            
            with st.expander(f"{icon} {rec.get('action', 'Recommendation')} [{priority} Priority]"):
                st.markdown(f"**Why it matters:** {rec.get('explanation', '')[:200]}...")
                if rec.get('code_snippet'):
                    st.code(rec.get('code_snippet'), language="python")
                st.caption("💡 Ask me in chat for more implementation details!")
        
        # Next steps
        st.markdown("### 📌 Your Next Steps")
        next_steps = st.session_state.results.get('report', {}).get('next_steps', [])
        for step in next_steps:
            st.markdown(f"- {step}")
        
        # Visualization
        st.markdown("### 📊 Compliance Dashboard")
        try:
            from PIL import Image
            if os.path.exists("outputs/visualization.png"):
                image = Image.open("outputs/visualization.png")
                st.image(image, use_container_width=True)
        except:
            st.info("Visualization will appear here after analysis")
    
    # Chat/Support section
    st.markdown("---")
    st.markdown("### 💬 Need Help? Ask the Copilot")
    
    # Chat input
    chat_col1, chat_col2 = st.columns([3, 1])
    with chat_col1:
        user_question = st.text_input("Ask a question:", placeholder="e.g., How do I implement bcrypt?")
    with chat_col2:
        ask_button = st.button("Send", use_container_width=True)
    
    if ask_button and user_question and st.session_state.orchestrator:
        with st.spinner("Thinking..."):
            response = st.session_state.orchestrator.answer_question(user_question)
            st.session_state.chat_history.append({
                "question": user_question,
                "answer": response,
                "timestamp": datetime.now().strftime("%H:%M:%S")
            })
    
    # Display chat history
    for chat in reversed(st.session_state.chat_history[-5:]):  # Show last 5
        with st.chat_message("user"):
            st.write(chat['question'])
        with st.chat_message("assistant", avatar="🛡️"):
            st.write(chat['answer'])
    
    # Quick action buttons
    if st.session_state.analysis_complete:
        st.markdown("### 🔧 Quick Actions")
        qa_cols = st.columns(4)
        
        with qa_cols[0]:
            if st.button("💻 Show me code for encryption"):
                response = st.session_state.orchestrator.answer_question("Show me code for implementing encryption")
                st.info(response[:300] + "...")
        
        with qa_cols[1]:
            if st.button("📄 Privacy policy template"):
                response = st.session_state.orchestrator.answer_question("Give me a privacy policy template")
                st.info(response[:300] + "...")
        
        with qa_cols[2]:
            if st.button("🔑 Explain consent requirements"):
                response = st.session_state.orchestrator.answer_question("What are the consent requirements for NDPR?")
                st.info(response[:300] + "...")
        
        with qa_cols[3]:
            if st.button("📊 Generate report"):
                report = st.session_state.results.get('report', {})
                st.download_button(
                    label="Download JSON Report",
                    data=json.dumps(report, indent=2),
                    file_name="compliance_report.json",
                    mime="application/json"
                )
    
    # Footer
    st.markdown('<div class="footer">Powered by Azure OpenAI • Real breach data from GDPR & cybersecurity incidents • Focused on Nigerian NDPR context</div>', unsafe_allow_html=True)


# Handle form submission
if 'submitted' in locals() or ('project_form' in locals() and submitted):
    if description and data_types:
        user_input = {
            'description': description,
            'industry': industry,
            'data_types': data_types,
            'target_audience': audience,
            'user_location': location,
            'security_measures': security_measures
        }
        
        results = run_analysis(user_input)
        if results:
            st.session_state.results = results
            st.session_state.analysis_complete = True
            st.rerun()
    else:
        st.error("Please fill in at least the project description and data types")


if __name__ == "__main__":
    # Check if datasets exist
    if not os.path.exists("data/Data_Breaches.csv") or not os.path.exists("data/all_fines.csv"):
        st.warning("⚠️ Dataset files not found! Please ensure 'Data_Breaches.csv' and 'all_fines.csv' are in the 'data/' folder.")
    
    main()