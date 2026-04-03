"""Orchestrator for multi-agent compliance system"""

from openai import AzureOpenAI
from typing import Dict, Any
import json
from datetime import datetime

from agents.data_analyst_agent import DataAnalystAgent
from agents.compliance_expert_agent import ComplianceExpertAgent
from agents.security_advisor_agent import SecurityAdvisorAgent
from agents.reporter_agent import ReporterAgent
from data.dataset_loader import DatasetLoader
from utils.visualization import create_compliance_dashboard
from config import REPORT_PATH, VISUALIZATION_PATH

class ComplianceOrchestrator:
    """Orchestrates all agents in sequential pipeline"""
    
    def __init__(self, client: AzureOpenAI):
        """Initialize all agents"""
        
        print("\n🤖 Initializing Compliance Copilot...")
        
        # Load datasets
        self.dataset_loader = DatasetLoader()
        self.insights = self.dataset_loader.load_all()
        
        # Initialize agents
        self.data_analyst = DataAnalystAgent(client, self.dataset_loader.breach_df, self.insights)
        self.compliance_expert = ComplianceExpertAgent(client, self.insights.get("fine_stats", {}))
        self.security_advisor = SecurityAdvisorAgent(client, self.insights)
        self.reporter = ReporterAgent(client)
        
        self.results = {}
    
    def run_sequential_pipeline(self, user_input: Dict) -> Dict:
        """
        Run agents in sequence: Data Analyst → Compliance Expert → Security Advisor → Reporter
        """
        
        print("\n" + "="*60)
        print("🚀 Starting Multi-Agent Compliance Analysis")
        print("="*60)
        
        # Extract user inputs
        description = user_input.get('description', '')
        industry = user_input.get('industry', 'Technology')
        data_types = user_input.get('data_types', [])
        target_audience = user_input.get('target_audience', ['Nigeria'])
        user_location = user_input.get('user_location', 'Nigeria')
        security_measures = user_input.get('security_measures', [])
        
        print(f"\n📝 Analyzing: {description}")
        print(f"   Industry: {industry}")
        print(f"   Data: {', '.join(data_types)}")
        print(f"   Audience: {', '.join(target_audience)}")
        
        # Step 1: Data Analyst Agent
        print("\n📊 [Agent 1/4] Data Analyst - Analyzing breach patterns...")
        self.results['analysis'] = self.data_analyst.analyze_for_project(description, industry)
        print(f"   ✅ Analyzed {self.results['analysis']['total_breaches_analyzed']:,} breaches")
        print(f"   📈 Risk level: {self.results['analysis']['risk_level']}")
        
        # Step 2: Compliance Expert Agent
        print("\n⚖️ [Agent 2/4] Compliance Expert - Identifying requirements...")
        self.results['compliance'] = self.compliance_expert.assess_compliance(
            description, data_types, user_location, target_audience
        )
        print(f"   ✅ Frameworks: {', '.join(self.results['compliance']['applicable_frameworks'])}")
        
        # Step 3: Security Advisor Agent
        print("\n🛡️ [Agent 3/4] Security Advisor - Generating recommendations...")
        self.results['security'] = self.security_advisor.recommend_actions(
            data_types, industry, security_measures
        )
        print(f"   ✅ Risk score: {self.results['security']['risk_score']}/100")
        print(f"   📋 {len(self.results['security']['recommendations'])} recommendations")
        
        # Step 4: Reporter Agent
        print("\n💬 [Agent 4/4] Reporter - Creating friendly report...")
        self.results['report'] = self.reporter.generate_report(
            self.results['analysis'],
            self.results['compliance'],
            self.results['security'],
            user_input
        )
        print("   ✅ Report ready!")
        
        return self.results
    
    def generate_outputs(self):
        """Generate final outputs"""
        
        print("\n📊 Generating visualization...")
        fig = create_compliance_dashboard(self.dataset_loader.breach_df, self.insights)
        fig.savefig(VISUALIZATION_PATH, dpi=100, bbox_inches='tight')
        print(f"   ✅ Saved to {VISUALIZATION_PATH}")
        
        # Save JSON report
        with open(REPORT_PATH, 'w') as f:
            json.dump(self.results['report'], f, indent=2, default=str)
        print(f"   ✅ Saved to {REPORT_PATH}")
        
        return fig, self.results['report']
    
    def print_summary(self):
        """Print friendly summary to console"""
        
        report = self.results.get('report', {})
        
        print("\n" + "="*60)
        print(f"{report.get('risk_emoji', '📋')} YOUR COMPLIANCE CHECKUP")
        print("="*60)
        
        print(f"\n{report.get('conversational_summary', 'Analysis complete!')}")
        
        print(f"\n📊 Risk Score: {report.get('risk_score', 50)}/100 ({report.get('risk_level', 'Medium')})")
        
        frameworks = report.get('applicable_frameworks', [])
        if frameworks:
            print(f"\n⚖️ Laws that apply: {', '.join(frameworks)}")
        
        print("\n✅ TOP RECOMMENDATIONS:")
        for i, rec in enumerate(report.get('recommendations', [])[:3], 1):
            print(f"\n   {i}. **{rec.get('action', 'Action')}** ({rec.get('priority', 'Medium')})")
            print(f"      {rec.get('explanation', '')[:150]}...")
        
        real_fines = report.get('real_fines', [])
        if real_fines:
            print("\n💰 REAL FINES FOR SIMILAR VIOLATIONS:")
            for fine in real_fines[:2]:
                print(f"   • {fine.get('company', 'Company')}: {fine.get('fine', 'Unknown')} - {fine.get('violation', '')[:50]}")
        
        print("\n📌 NEXT STEPS:")
        for step in report.get('next_steps', []):
            print(f"   {step}")
        
        print("\n" + "="*60)
        print("💬 Need help? Ask me about any recommendation!")
        print("   Try: 'How do I implement bcrypt?' or 'Give me a privacy policy template'")
        print("="*60)
    
    def answer_question(self, question: str) -> str:
        """Answer follow-up questions"""
        context = self.results.get('report', {})
        return self.reporter.answer_followup(question, context)