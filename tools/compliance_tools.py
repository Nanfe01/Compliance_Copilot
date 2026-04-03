"""Custom tools for function calling"""

from typing import Dict, List

def search_compliance_framework(framework_name: str, data_type: str) -> str:
    """
    Search for specific compliance requirements in a framework
    
    Args:
        framework_name: NDPR, GDPR, PCI DSS, HIPAA, CCPA
        data_type: email, phone, payment, health, general
    
    Returns:
        Relevant compliance requirements with penalties
    """
    
    frameworks = {
        "NDPR": {
            "email": """📧 NDPR Requirements for Email:
• Obtain explicit consent before collecting emails
• Provide clear opt-out mechanism in every email
• Store emails with encryption at rest
• Disclose email usage in privacy policy
• ⚠️ Penalty: Up to ₦10,000,000 or 2% of annual revenue""",
            
            "phone": """📱 NDPR Requirements for Phone Numbers:
• Get explicit consent BEFORE sending any SMS
• Separate consent checkbox for SMS vs email
• Store phone numbers with encryption
• Document consent with timestamp
• ⚠️ Penalty: Up to ₦5,000,000 for non-compliance""",
            
            "payment": """💳 NDPR Requirements for Payment Data:
• MUST comply with PCI DSS standards
• Never store CVV numbers
• Use tokenization for all payment processing
• Implement strong access controls
• ⚠️ Penalty: Up to ₦20,000,000 for data breach""",
            
            "general": """⚖️ NDPR General Requirements:
• Appoint Data Protection Officer if processing >10,000 data subjects
• Conduct Data Protection Impact Assessment
• Register with NITDA
• Report breaches within 72 hours
• ⚠️ Penalty: Up to ₦10,000,000 or 2% of annual revenue"""
        },
        
        "GDPR": {
            "email": """📧 GDPR Requirements for Email:
• Article 6: Lawful basis required (consent/contract)
• Article 7: Clear, affirmative consent mechanism
• Article 17: Right to erasure (users can delete data)
• ⚠️ Penalty: Up to €20,000,000 or 4% of global revenue""",
            
            "phone": """📱 GDPR Requirements for Phone:
• Article 6: Specific, informed consent required
• Article 32: Security of processing required
• Document all consent records
• ⚠️ Penalty: Up to €10,000,000 or 2% of global revenue""",
            
            "payment": """💳 GDPR Requirements for Payment:
• Article 32: Implement appropriate security measures
• Article 25: Data protection by design and default
• Use pseudonymization where possible
• ⚠️ Penalty: Up to €20,000,000 or 4% of global revenue""",
            
            "general": """⚖️ GDPR General Requirements:
• Maintain Record of Processing Activities
• Conduct Data Protection Impact Assessment
• Report breaches within 72 hours
• Appoint DPO if required
• ⚠️ Penalty: Up to €20,000,000 or 4% of global revenue"""
        },
        
        "PCI DSS": {
            "payment": """💳 PCI DSS Requirements:
• Requirement 3: Protect stored cardholder data
• Requirement 4: Encrypt transmission over public networks
• Requirement 6: Develop and maintain secure applications
• NEVER store CVV or PIN data
• ⚠️ Penalty: Up to $500,000 monthly or loss of processing ability""",
            
            "general": """🔒 PCI DSS Compliance:
• Complete Self-Assessment Questionnaire annually
• Quarterly network vulnerability scans
• Maintain compliance documentation
• Restrict access to cardholder data"""
        }
    }
    
    framework_data = frameworks.get(framework_name, {})
    result = framework_data.get(data_type, framework_data.get("general", f"📋 {framework_name} requirements not found"))
    
    return result


def calculate_risk_score(data_types: List[str], security_measures: List[str], user_location: str) -> Dict:
    """
    Calculate risk score based on data types and security measures
    
    Args:
        data_types: List of data types collected
        security_measures: List of security measures implemented
        user_location: Where users are located
    
    Returns:
        Risk assessment dictionary
    """
    
    risk_weights = {
        "email": 10,
        "phone": 15,
        "address": 20,
        "payment": 50,
        "payment_info": 50,
        "credit_card": 60,
        "health": 80,
        "health_records": 80,
        "ssn": 90,
        "passwords": 40,
        "government_id": 90,
        "api_keys": 45,
        "user_messages": 15
    }
    
    security_effectiveness = {
        "encryption": 0.5,
        "access_control": 0.7,
        "regular_audits": 0.8,
        "consent": 0.6,
        "consent_mechanism": 0.6,
        "privacy_policy": 0.9,
        "tokenization": 0.4,
        "mfa": 0.5,
        "bcrypt": 0.3,
        "hashing": 0.3
    }
    
    # Calculate base risk
    total_risk = 0
    for dt in data_types:
        weight = risk_weights.get(dt, 5)
        total_risk += weight
    
    # Apply security measures
    for measure in security_measures:
        measure_lower = measure.lower()
        for key, multiplier in security_effectiveness.items():
            if key in measure_lower:
                total_risk *= multiplier
                break
    
    # Location penalty
    location_penalty = 1.0
    if user_location.lower() in ["eu", "europe", "european union"]:
        location_penalty = 1.5
    elif user_location.lower() in ["nigeria", "ng"]:
        location_penalty = 1.2
    
    final_risk = min(100, total_risk * location_penalty)
    
    # Determine risk level
    if final_risk > 70:
        risk_level = "High"
        urgency = "⚠️ Immediate action required - high risk of breach or fine"
    elif final_risk > 40:
        risk_level = "Medium"
        urgency = "📌 Address within 30 days to reduce risk"
    else:
        risk_level = "Low"
        urgency = "✅ Good baseline - maintain and monitor"
    
    # Generate recommendations
    recommendations = []
    for dt in data_types:
        if dt in ["payment", "payment_info", "credit_card"] and "tokenization" not in str(security_measures).lower():
            recommendations.append("Implement payment tokenization using Stripe/Paystack")
        if dt in ["passwords"] and "bcrypt" not in str(security_measures).lower():
            recommendations.append("Hash passwords with bcrypt library")
        if dt in ["email", "phone"] and "consent" not in str(security_measures).lower():
            recommendations.append("Add consent checkboxes before collecting data")
    
    if "encryption" not in str(security_measures).lower():
        recommendations.append("Implement encryption at rest and in transit (HTTPS)")
    if "privacy_policy" not in str(security_measures).lower() and "privacy policy" not in str(security_measures).lower():
        recommendations.append("Create and display a privacy policy")
    
    return {
        "risk_score": round(final_risk, 2),
        "risk_level": risk_level,
        "urgency": urgency,
        "recommendations": recommendations[:5]
    }


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_compliance_framework",
            "description": "Search compliance requirements for specific frameworks and data types",
            "parameters": {
                "type": "object",
                "properties": {
                    "framework_name": {
                        "type": "string",
                        "enum": ["NDPR", "GDPR", "PCI DSS", "HIPAA", "CCPA"]
                    },
                    "data_type": {
                        "type": "string",
                        "enum": ["email", "phone", "payment", "health", "general"]
                    }
                },
                "required": ["framework_name", "data_type"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_risk_score",
            "description": "Calculate risk score based on data collection and security measures",
            "parameters": {
                "type": "object",
                "properties": {
                    "data_types": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "security_measures": {
                        "type": "array",
                        "items": {"type": "string"}
                    },
                    "user_location": {
                        "type": "string"
                    }
                },
                "required": ["data_types", "security_measures", "user_location"]
            }
        }
    }
]