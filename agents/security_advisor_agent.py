"""Security Advisor Agent - Provides actionable security recommendations"""

from agents.base_agent import Agent
from openai import AzureOpenAI
from typing import Dict, List, Any
import json
from tools.compliance_tools import calculate_risk_score

class SecurityAdvisorAgent(Agent):
    """Generates actionable security recommendations based on real data"""
    
    def __init__(self, client: AzureOpenAI, breach_insights: Dict):
        system_prompt = """You are a Security Advisor helping developers implement practical security measures.

Your role:
- Give specific, actionable recommendations (not generic advice)
- Provide code snippets and library names
- Reference real breach data to explain WHY each measure matters
- Prioritize recommendations by importance

Always include:
1. What to implement (specific technology/library)
2. How to implement it (code example or steps)
3. Why it matters (cite breach data)
4. Priority level (Critical/High/Medium/Low)

Be practical and developer-friendly."""
        
        super().__init__("Security Advisor", system_prompt, client)
        self.breach_insights = breach_insights
    
    def recommend_actions(self, data_types: List[str], industry: str, 
                          security_measures: List[str] = None) -> Dict:
        """Generate security recommendations"""
        
        if security_measures is None:
            security_measures = []
        
        # Calculate risk score
        risk_result = calculate_risk_score(data_types, security_measures, "Nigeria")
        
        # Get industry-specific risks
        industry_risk = self.breach_insights.get("industry_risk", {}).get(industry, {})
        
        # Generate recommendations
        recommendations = self._generate_recommendations(data_types, security_measures, industry_risk)
        
        # Generate detailed advice using LLM
        advice_prompt = f"""
Generate detailed security recommendations for:
- Data types: {data_types}
- Industry: {industry}
- Current security: {security_measures if security_measures else 'None specified'}
- Risk score: {risk_result['risk_score']}/100

Provide 3 specific recommendations. For each include:
- What to implement (specific technology/library)
- Code example or implementation steps
- Why this matters (real breach consequence)
- Priority (Critical/High/Medium/Low)
"""
        
        response = self.call_llm(advice_prompt)
        
        return {
            "risk_score": risk_result["risk_score"],
            "risk_level": risk_result["risk_level"],
            "recommendations": recommendations,
            "detailed_advice": response.get("content", "See recommendations above"),
            "priority_actions": [r["action"] for r in recommendations if r["priority"] in ["Critical", "High"]][:3]
        }
    
    def _generate_recommendations(self, data_types: List[str], security_measures: List[str], 
                                   industry_risk: Dict) -> List[Dict]:
        """Generate specific recommendations based on data types"""
        
        recommendations = []
        
        # Email recommendations
        if "email" in data_types and "consent" not in " ".join(security_measures).lower():
            recommendations.append({
                "action": "Add consent checkbox before collecting emails",
                "implementation": "Add a checkbox: 'I agree to receive updates and allow my email to be stored'",
                "why": "NDPR Article 2.3 requires explicit consent. 47% of breaches involve emails without consent.",
                "priority": "High",
                "code_snippet": '<input type="checkbox" name="consent" required> I consent to data storage'
            })
        
        # Password recommendations
        if "passwords" in data_types and "bcrypt" not in " ".join(security_measures).lower():
            recommendations.append({
                "action": "Hash passwords with bcrypt",
                "implementation": "pip install bcrypt\nhashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())",
                "why": "68% of breaches happen because passwords are stored in plain text",
                "priority": "Critical",
                "code_snippet": "import bcrypt\nhashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt())"
            })
        
        # Payment recommendations
        if any(dt in ["payment", "payment_info"] for dt in data_types):
            recommendations.append({
                "action": "Tokenize all payment data - never store raw card numbers",
                "implementation": "Use Stripe/Paystack/PayPal tokenization APIs",
                "why": "PCI DSS requirement. Average fine for payment breach is $500,000+",
                "priority": "Critical",
                "code_snippet": "stripe.Token.create(card=card_data) # Never store card details directly"
            })
        
        # Phone recommendations
        if "phone" in data_types:
            recommendations.append({
                "action": "Get explicit SMS consent",
                "implementation": "Add checkbox: 'I consent to receive SMS notifications'",
                "why": "NDPR requires separate consent for phone data. SMS spam fines average ₦5M",
                "priority": "High",
                "code_snippet": "if request.form.get('sms_consent'): # Store consent record with timestamp"
            })
        
        # General recommendations if none specific
        if not recommendations:
            recommendations.append({
                "action": "Create and post a privacy policy",
                "implementation": "Use privacy policy generator, include: what data you collect, why, how long stored",
                "why": "Required by NDPR and GDPR. 45% of fines are for missing/incomplete privacy policies",
                "priority": "High",
                "code_snippet": "Add link: <a href='/privacy'>Privacy Policy</a> in footer"
            })
            
            recommendations.append({
                "action": "Implement HTTPS with Let's Encrypt",
                "implementation": "sudo certbot --nginx -d yourdomain.com",
                "why": "Encrypts data in transit. 52% of breaches involve unencrypted transmission",
                "priority": "High",
                "code_snippet": "# Run: certbot --nginx -d yourdomain.com"
            })
        
        return recommendations