"""Compliance Expert Agent - Maps breaches to frameworks"""

from agents.base_agent import Agent
from openai import AzureOpenAI
from typing import Dict, List, Any
import json
from tools.compliance_tools import search_compliance_framework

class ComplianceExpertAgent(Agent):
    """Identifies applicable compliance frameworks based on real data"""
    
    def __init__(self, client: AzureOpenAI, fine_insights: Dict):
        system_prompt = """You are a Compliance Expert specializing in NDPR, GDPR, and international frameworks.

Your role is to:
- Identify which laws apply to a project based on data types and location
- Explain compliance requirements in simple, developer-friendly language
- Reference real fines and violations from actual enforcement actions
- Help developers avoid common compliance mistakes

Key frameworks:
- NDPR (Nigeria) - focus on Nigerian projects
- GDPR (Europe) - for EU users
- PCI DSS - for payment data
- HIPAA - for health data
- CCPA - for California users

Always mention real fine amounts to show the cost of non-compliance.
Be helpful, not scary. Focus on what developers need to DO."""
        
        super().__init__("Compliance Expert", system_prompt, client)
        self.fine_insights = fine_insights
    
    def assess_compliance(self, project_description: str, data_types: List[str], 
                          user_location: str, target_audience: List[str]) -> Dict:
        """Assess which compliance frameworks apply"""
        
        applicable_frameworks = []
        
        # Always consider NDPR for Nigerian projects
        if "Nigeria" in target_audience or user_location.lower() == "nigeria":
            applicable_frameworks.append("NDPR")
        
        # GDPR for EU audience
        if any(loc in ["EU", "Europe", "European Union", "UK"] for loc in target_audience):
            applicable_frameworks.append("GDPR")
        
        # PCI DSS for payment data
        if any(dt in ["payment", "credit_card", "card"] for dt in data_types):
            applicable_frameworks.append("PCI DSS")
        
        # HIPAA for health data
        if any(dt in ["health", "medical", "patient"] for dt in data_types):
            applicable_frameworks.append("HIPAA")
        
        # CCPA for California
        if "California" in target_audience or "US" in target_audience:
            applicable_frameworks.append("CCPA")
        
        # Get requirements for each framework
        requirements = {}
        for framework in applicable_frameworks[:2]:  # Limit to top 2
            for data_type in data_types[:2]:  # Limit to top 2 data types
                result = search_compliance_framework(framework, data_type)
                requirements[f"{framework}_{data_type}"] = result
        
        # Get real fine examples
        fine_examples = self._get_relevant_fines(applicable_frameworks)
        
        # Generate assessment
        assessment_prompt = f"""
Project: {project_description}
Data types: {data_types}
Location: {user_location}
Target audience: {target_audience}

Applicable frameworks: {applicable_frameworks}

Key requirements:
{json.dumps(requirements, indent=2)[:500]}

Real fines for similar violations:
{json.dumps(fine_examples, indent=2)[:500]}

Provide:
1. Which frameworks definitely apply (and why)
2. The most important compliance action they need to take TODAY
3. Estimated cost of non-compliance (reference real fines)
4. A simple checklist of what they need to implement
"""
        
        response = self.call_llm(assessment_prompt)
        
        return {
            "applicable_frameworks": applicable_frameworks,
            "requirements": requirements,
            "fine_examples": fine_examples,
            "assessment": response.get("content", "Compliance assessment complete"),
            "priority_action": self._get_priority_action(applicable_frameworks, data_types)
        }
    
    def _get_relevant_fines(self, frameworks: List[str]) -> List[Dict]:
        """Get real fine examples for relevant frameworks"""
        examples = []
        
        # Sample real fines from the dataset
        real_fines = [
            {"framework": "GDPR", "company": "British Airways", "fine": "£20,000,000", "violation": "Data breach security failure"},
            {"framework": "GDPR", "company": "Marriott", "fine": "£18,400,000", "violation": "Insufficient security measures"},
            {"framework": "GDPR", "company": "Google", "fine": "€50,000,000", "violation": "Lack of transparency and consent"},
            {"framework": "NDPR", "company": "MultiChoice Nigeria", "fine": "₦766,242,500", "violation": "Privacy rights breach"},
            {"framework": "NDPR", "company": "Fidelity Bank", "fine": "₦555,800,000", "violation": "Customer data privacy violation"},
            {"framework": "GDPR", "company": "Meta", "fine": "€1,200,000,000", "violation": "Cross-border data transfer violation"}
        ]
        
        for fine in real_fines:
            if fine["framework"] in frameworks:
                examples.append(fine)
                if len(examples) >= 2:
                    break
        
        return examples
    
    def _get_priority_action(self, frameworks: List[str], data_types: List[str]) -> str:
        """Get the single most important compliance action"""
        
        if "NDPR" in frameworks:
            return "Appoint a Data Protection Officer (if processing >10,000 data subjects) and register with NITDA"
        
        if "PCI DSS" in frameworks:
            return "Never store CVV codes. Use tokenization for payment processing"
        
        if "GDPR" in frameworks:
            return "Add consent checkboxes and privacy policy before collecting any personal data"
        
        if "HIPAA" in frameworks:
            return "Encrypt all health data and sign Business Associate Agreements with vendors"
        
        return "Create and post a privacy policy explaining what data you collect and why"