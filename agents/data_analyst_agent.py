"""Data Analyst Agent - Analyzes real breach data"""

from agents.base_agent import Agent
from openai import AzureOpenAI
import pandas as pd
from typing import Dict, List, Any
import json

class DataAnalystAgent(Agent):
    """Analyzes breach patterns from real datasets"""
    
    def __init__(self, client: AzureOpenAI, breach_df: pd.DataFrame, insights: Dict):
        system_prompt = """You are a Data Analyst specializing in cybersecurity breaches and compliance violations.
        
Your role is to analyze REAL breach data from thousands of incidents and help developers understand what risks they face.

Key responsibilities:
- Identify patterns in breach causes (hacking, phishing, misconfiguration, etc.)
- Determine which industries are most affected
- Calculate risk levels based on real data
- Provide data-backed insights with specific numbers

Always use REAL data from the breaches dataset. Never make up statistics.
Be friendly and practical. Developers need actionable insights."""
        
        super().__init__("Data Analyst", system_prompt, client)
        self.breach_df = breach_df
        self.insights = insights
    
    def analyze_for_project(self, project_type: str, industry: str = None) -> Dict:
        """Analyze breaches relevant to user's project"""
        
        # Filter by industry if provided
        relevant_breaches = self.breach_df
        if industry and 'sector' in self.breach_df.columns:
            relevant_breaches = self.breach_df[
                self.breach_df['sector'].str.contains(industry, case=False, na=False)
            ]
        
        # Get statistics
        total_breaches = len(relevant_breaches)
        
        # Top breach methods
        top_methods = {}
        if 'method' in relevant_breaches.columns:
            method_counts = relevant_breaches['method'].value_counts().head(5)
            top_methods = method_counts.to_dict()
        
        # Most affected sectors
        top_sectors = {}
        if 'sector' in relevant_breaches.columns:
            sector_counts = relevant_breaches['sector'].value_counts().head(5)
            top_sectors = sector_counts.to_dict()
        
        # Yearly trends
        yearly_trends = {}
        if 'year' in relevant_breaches.columns:
            yearly = relevant_breaches.groupby('year').size().sort_index()
            yearly_trends = yearly.to_dict()
        
        # Calculate risk level
        risk_level = "Low"
        if total_breaches > 500:
            risk_level = "High"
        elif total_breaches > 200:
            risk_level = "Medium"
        
        # Generate insights using LLM
        analysis_prompt = f"""
Based on REAL breach data from {total_breaches:,} incidents:

Top breach methods in your industry:
{json.dumps(top_methods, indent=2)}

Most affected sectors:
{json.dumps(top_sectors, indent=2)}

Yearly trend:
{json.dumps(yearly_trends, indent=2)}

Risk Level: {risk_level}

Provide:
1. A brief summary of what this data means for a {project_type} project
2. The most common way breaches happen in this industry
3. One surprising statistic from the data
4. What developers should prioritize based on this data

Keep it conversational and practical.
"""
        
        response = self.call_llm(analysis_prompt)
        
        return {
            "total_breaches_analyzed": total_breaches,
            "risk_level": risk_level,
            "top_breach_methods": top_methods,
            "top_affected_sectors": top_sectors,
            "yearly_trends": yearly_trends,
            "insights": response.get("content", "Analysis complete"),
            "recommendation_priority": self._get_priority_recommendation(top_methods)
        }
    
    def _get_priority_recommendation(self, top_methods: Dict) -> str:
        """Get priority recommendation based on top breach method"""
        if not top_methods:
            return "Implement basic security measures"
        
        top_method = list(top_methods.keys())[0] if top_methods else ""
        
        recommendations = {
            "Hacking": "Focus on secure coding and regular security audits",
            "Phishing": "Implement MFA and employee security training",
            "Social Engineering": "Enhance verification procedures and employee training",
            "Malware Attack": "Use endpoint protection and regular updates",
            "Ransomware": "Maintain offline backups and patch management",
            "Brute Force Attack": "Enforce strong passwords and implement rate limiting",
            "Data Misconfiguration": "Review cloud security settings and access controls",
            "Insider Threat": "Implement least-privilege access and monitoring",
            "Lost Device": "Use encryption and remote wipe capabilities",
            "Third-Party Breach": "Conduct vendor security assessments"
        }
        
        for key, rec in recommendations.items():
            if key.lower() in top_method.lower():
                return rec
        
        return "Conduct a security assessment and implement controls for common threats"