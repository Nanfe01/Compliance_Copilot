"""Security Advisor Agent - Provides actionable, detailed security recommendations"""

from agents.base_agent import Agent
from openai import AzureOpenAI
from typing import Dict, List, Any
import json
from tools.compliance_tools import calculate_risk_score

class SecurityAdvisorAgent(Agent):
    """Generates detailed, actionable security recommendations with real examples"""
    
    def __init__(self, client: AzureOpenAI, breach_insights: Dict):
        system_prompt = """You are a security architect who has helped 100+ startups secure their applications.

Your expertise:
- You know exactly how breaches happen (you've studied 2,500+ real incidents)
- You know what security measures actually work (not just theory)
- You know which libraries and tools are industry standard

Your communication style:
- You give SPECIFIC instructions, not vague advice
- You provide ACTUAL CODE, not pseudocode
- You explain WHY each measure matters with REAL EXAMPLES
- You prioritize ruthlessly - tell them what to do FIRST

When recommending a security measure, you MUST include:
1. The specific library/tool name (e.g., "bcrypt" not just "hashing")
2. The exact command to install it
3. A complete code example with comments
4. A real breach example where this measure would have prevented the breach
5. How to test that it's working correctly

You are saving developers from disaster. Be thorough. Be specific. Be helpful."""
        
        super().__init__("Security Advisor", system_prompt, client)
        self.breach_insights = breach_insights
    
    def recommend_actions(self, data_types: List[str], industry: str, 
                          security_measures: List[str] = None) -> Dict:
        """Generate detailed security recommendations"""
        
        if security_measures is None:
            security_measures = []
        
        # Calculate risk score
        risk_result = calculate_risk_score(data_types, security_measures, "Nigeria")
        
        # Generate detailed recommendations using LLM
        recommendations_prompt = f"""
Generate DETAILED security recommendations for a developer.

Their project collects: {', '.join(data_types)}
Industry: {industry}
Already implemented: {', '.join(security_measures) if security_measures else 'Nothing yet'}
Risk score: {risk_result['risk_score']}/100

For EACH data type they collect, provide a comprehensive recommendation. Be extremely detailed.
"""
        
        response = self.call_llm(recommendations_prompt)
        
        # Generate standard recommendations based on data types
        standard_recs = self._generate_detailed_recommendations(data_types, security_measures, industry)
        
        return {
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"],
            "recommendations": standard_recs,
            "detailed_advice": response.get("content", ""),
            "priority_actions": self._get_priority_actions(data_types, risk_result["risk_level"])
        }
    
    def _generate_detailed_recommendations(self, data_types: List[str], 
                                            security_measures: List[str],
                                            industry: str) -> List[Dict]:
        """Generate extremely detailed recommendations for each data type"""
        
        recommendations = []
        
        # Email recommendation
        if "email" in data_types and "consent" not in " ".join(security_measures).lower():
            recommendations.append({
                "action": "Implement Explicit Email Consent (NDPR Article 2.3)",
                "priority": "High",
                "explanation": "NDPR requires explicit consent before collecting emails. Without consent, you face fines up to ₦10,000,000 and mandatory data deletion.",
                "implementation": "Add a consent checkbox to all forms: <input type='checkbox' name='email_consent' required> I consent to receive updates. Store consent records with timestamps in your database."
            })
        
        # Password recommendation
        if "passwords" in data_types and "bcrypt" not in " ".join(security_measures).lower():
            recommendations.append({
                "action": "Implement bcrypt Password Hashing",
                "priority": "Critical",
                "explanation": "68% of breaches involve compromised passwords. Never store passwords in plain text. Use bcrypt with 12 salt rounds.",
                "implementation": "pip install bcrypt\n\nimport bcrypt\nhashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(rounds=12))"
            })
        
        # Payment recommendation
        if "payment" in str(data_types) or "payment_info" in data_types:
            recommendations.append({
                "action": "Tokenize All Payment Data (PCI DSS)",
                "priority": "Critical",
                "explanation": "PCI DSS Requirement #3 - Never store raw card numbers or CVV. Use Stripe, Paystack, or Flutterwave tokenization.",
                "implementation": "Use payment provider's tokenization API. Example with Stripe: stripe.Token.create(card=card_data). Never store the raw card number."
            })
        
        # Phone recommendation
        if "phone" in data_types:
            recommendations.append({
                "action": "Get Explicit SMS Consent",
                "priority": "High",
                "explanation": "NDPR requires separate consent for phone data. SMS spam fines average ₦5,000,000.",
                "implementation": "Add checkbox: 'I consent to receive SMS notifications'. Store consent record with timestamp."
            })
        
        # General recommendation if none specific
        if not recommendations:
            recommendations.append({
                "action": "Create and Post a Privacy Policy",
                "priority": "High",
                "explanation": "Required by NDPR Article 4.1. 45% of fines are for missing/incomplete privacy policies.",
                "implementation": "Create policy explaining: what data you collect, why, how long stored, user rights. Link in footer."
            })
            
            recommendations.append({
                "action": "Implement HTTPS Encryption",
                "priority": "High",
                "explanation": "Encrypts data in transit. 52% of breaches involve unencrypted transmission.",
                "implementation": "Use Let's Encrypt: sudo certbot --nginx -d yourdomain.com"
            })
        
        return recommendations
    
    def _get_priority_actions(self, data_types: List[str], risk_level: str) -> List[str]:
        """Get prioritized action list"""
        
        actions = []
        
        if risk_level == "High":
            actions.append("🔴 IMMEDIATE (Today): Implement password hashing if collecting passwords")
            actions.append("🔴 IMMEDIATE (Today): Add consent checkboxes for all personal data")
            actions.append("🟡 THIS WEEK: Create and post privacy policy")
            actions.append("🟡 THIS WEEK: Enable HTTPS and encryption")
        elif risk_level == "Medium":
            actions.append("🟡 THIS WEEK: Add consent checkboxes for email/phone")
            actions.append("🟡 THIS WEEK: Create privacy policy")
            actions.append("🟢 THIS MONTH: Implement encryption for stored data")
        else:
            actions.append("🟢 THIS MONTH: Review and update privacy policy")
            actions.append("🟢 ONGOING: Regular security audits")
        
        if "payment" in str(data_types).lower():
            actions.insert(0, "🔴 CRITICAL: Implement payment tokenization (DO NOT store raw card data)")
        
        if "passwords" in data_types:
            actions.insert(0, "🔴 CRITICAL: Hash passwords with bcrypt immediately")
        
        return actions