"""
Streamlit Frontend for AI Compliance & Security Copilot
"""

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import json
import os
import sys

# Page config - MUST be first Streamlit command
st.set_page_config(
    page_title="AI Compliance Copilot",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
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
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'results' not in st.session_state:
    st.session_state.results = None

def get_azure_credentials():
    """Get Azure credentials from secrets or environment"""
    try:
        # Try Streamlit secrets first
        if hasattr(st, 'secrets'):
            endpoint = st.secrets.get("AZURE_OPENAI_ENDPOINT")
            key = st.secrets.get("AZURE_OPENAI_KEY")
            deployment = st.secrets.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
            api_version = st.secrets.get("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
            if endpoint and key:
                return endpoint, key, deployment, api_version
    except:
        pass
    
    # Try environment variables
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    key = os.getenv("AZURE_OPENAI_KEY")
    deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview")
    
    return endpoint, key, deployment, api_version

def run_mock_analysis(user_input):
    """Run mock analysis when Azure is not available"""
    return {
        'report': {
            'risk_score': 55,
            'risk_level': 'Medium',
            'conversational_summary': f"Hey! 👋 Thanks for sharing your {user_input.get('description', 'project')}. Based on our analysis of real breach data, here's what you need to know about compliance.",
            'applicable_frameworks': ['NDPR'],
            'recommendations': [
                {
                    'action': 'Add consent checkboxes before collecting data',
                    'priority': 'High', 
                    'explanation': 'Required by NDPR Article 2.3 - users must explicitly consent to data collection',
                    'code_snippet': '<input type="checkbox" name="consent" required> I consent to data storage'
                },
                {
                    'action': 'Create and post a privacy policy',
                    'priority': 'High',
                    'explanation': 'Users need to know what data you collect, why, and how long you keep it',
                    'code_snippet': 'Add link: <a href="/privacy">Privacy Policy</a> in footer'
                },
                {
                    'action': 'Implement encryption for stored data',
                    'priority': 'Medium',
                    'explanation': 'Protect user data from breaches - 68% of breaches involve unencrypted data',
                    'code_snippet': '# Use AES-256 encryption for sensitive data'
                }
            ],
            'next_steps': [
                '🔴 Review NDPR requirements for Nigerian compliance',
                '🟡 Document all data collection practices',
                '🟢 Set up consent logging system'
            ],
            'real_fines': [
                {'company': 'MultiChoice Nigeria', 'fine': '₦766,242,500', 'violation': 'Privacy rights breach'},
                {'company': 'Fidelity Bank', 'fine': '₦555,800,000', 'violation': 'Customer data privacy violation'}
            ]
        }
    }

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
        st.markdown("### 🎯 About")
        st.markdown("""
        This AI-powered copilot helps you understand:
        - **Which laws apply** to your project
        - **What risks** you need to address
        - **How to implement** security measures
        
        Powered by real breach data and compliance records.
        """)
        
        st.markdown("---")
        st.markdown("### 📊 Supported Frameworks")
        st.markdown("""
        - 🇳🇬 **NDPR** (Nigeria)
        - 🇪🇺 **GDPR** (Europe)
        - 💳 **PCI DSS** (Payments)
        - 🏥 **HIPAA** (Healthcare)
        """)
        
        st.markdown("---")
        st.markdown("### 🔗 Links")
        st.markdown("[📖 GitHub Repository](https://github.com/Nanfe01/Compliance_Copilot)")
    
    # Main content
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
                 "passwords", "health_records", "user_messages"],
                help="Select all types of personal data your app collects"
            )
            
            audience = st.multiselect(
                "Where are your users located?",
                ["Nigeria", "EU", "US", "UK", "Canada", "Global"],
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
                    ["encryption", "consent", "privacy_policy", "access_control", "bcrypt"]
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
            
            The AI will analyze real breach data to give you personalized recommendations.
            """)
            
            # Show example
            with st.expander("📖 See example"):
                st.markdown("""
                **Example Project:**
                - **Description:** A student chatbot for homework help
                - **Industry:** Education
                - **Data:** email, phone
                - **Users:** Nigeria
                
                **What you'll get:**
                - NDPR compliance requirements
                - Risk score based on real breaches
                - Specific code-level recommendations
                """)
    
    # Handle form submission
    if submitted:
        if not description:
            st.error("Please describe your project")
            return
        
        if not data_types:
            st.error("Please select at least one data type")
            return
        
        with st.spinner("🤖 Running multi-agent analysis..."):
            user_input = {
                'description': description,
                'industry': industry,
                'data_types': data_types,
                'target_audience': audience,
                'user_location': location,
                'security_measures': security_measures
            }
            
            # Check for Azure credentials
            endpoint, key, deployment, api_version = get_azure_credentials()
            
            if endpoint and key:
                try:
                    from openai import AzureOpenAI
                    client = AzureOpenAI(
                        azure_endpoint=endpoint,
                        api_key=key,
                        api_version=api_version
                    )
                    
                    # Import orchestrator and run real analysis
                    from orchestrator.compliance_orchestrator import ComplianceOrchestrator
                    orchestrator = ComplianceOrchestrator(client)
                    results = orchestrator.run_sequential_pipeline(user_input)
                    st.session_state.results = results
                    st.success("✅ Analysis complete!")
                    
                except Exception as e:
                    st.warning(f"⚠️ Using demo mode: {str(e)[:100]}")
                    st.session_state.results = run_mock_analysis(user_input)
                    st.info("💡 Demo mode active - add Azure credentials for full analysis")
            else:
                st.info("💡 Running in demo mode. Add Azure OpenAI credentials for enhanced analysis.")
                st.session_state.results = run_mock_analysis(user_input)
            
            st.session_state.analysis_complete = True
            st.rerun()
    
    # Display results
    if st.session_state.analysis_complete and st.session_state.results:
        st.markdown("---")
        
        report = st.session_state.results.get('report', st.session_state.results)
        
        # Risk score
        risk_score = report.get('risk_score', 50)
        risk_level = report.get('risk_level', 'Medium')
        
        if risk_level == "High":
            st.markdown(f'<div class="risk-high"><h3>⚠️ Risk Score: {risk_score}/100 (High Risk)</h3><p>Immediate action required!</p></div>', unsafe_allow_html=True)
        elif risk_level == "Medium":
            st.markdown(f'<div class="risk-medium"><h3>📊 Risk Score: {risk_score}/100 (Medium Risk)</h3><p>Address within 30 days</p></div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="risk-low"><h3>✅ Risk Score: {risk_score}/100 (Low Risk)</h3><p>Good baseline - monitor and maintain</p></div>', unsafe_allow_html=True)
        
        # Summary
        st.markdown("### 📋 Executive Summary")
        st.markdown(report.get('conversational_summary', 'Analysis complete'))
        
        # Frameworks
        frameworks = report.get('applicable_frameworks', [])
        if frameworks:
            st.markdown("### ⚖️ Applicable Laws")
            st.markdown(f"**{', '.join(frameworks)}**")
        
        # Real fines
        real_fines = report.get('real_fines', [])
        if real_fines:
            with st.expander("💰 Real Fines (Learn from others)"):
                for fine in real_fines:
                    st.markdown(f"**{fine.get('company', 'Unknown')}**")
                    st.caption(f"Fine: {fine.get('fine', 'Unknown')} | Violation: {fine.get('violation', '')[:100]}")
                    st.markdown("---")
        
        # Recommendations
        st.markdown("### ✅ Actionable Recommendations")
        recommendations = report.get('recommendations', [])
        
        for rec in recommendations:
            priority = rec.get('priority', 'Medium')
            if priority == "Critical":
                icon = "🔴"
            elif priority == "High":
                icon = "🟠"
            else:
                icon = "🟡"
            
            with st.expander(f"{icon} {rec.get('action', 'Recommendation')} [{priority} Priority]"):
                st.markdown(f"**Why it matters:** {rec.get('explanation', 'No explanation')}")
                if rec.get('code_snippet'):
                    st.code(rec.get('code_snippet'), language="html" if "<" in rec.get('code_snippet', '') else "python")
                st.caption("💡 Need more details? Ask in the chat below!")
        
        # Next steps
        st.markdown("### 📌 Your Next Steps")
        for step in report.get('next_steps', []):
            st.markdown(f"- {step}")
        
        # Download button
        st.download_button(
            label="📥 Download Report (JSON)",
            data=json.dumps(report, indent=2),
            file_name=f"compliance_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json"
        )
        
        # Reset button
        if st.button("🔄 Analyze Another Project"):
            st.session_state.analysis_complete = False
            st.session_state.results = None
            st.rerun()

if __name__ == "__main__":
    main()