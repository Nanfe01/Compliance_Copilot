"""Reporter Agent - Generates comprehensive, insightful compliance reports"""

from agents.base_agent import Agent
from openai import AzureOpenAI
from typing import Dict, List, Any
import json
from datetime import datetime

class ReporterAgent(Agent):
    """Generates detailed, actionable compliance reports with real insights"""
    
    def __init__(self, client: AzureOpenAI):
        system_prompt = """You are a senior compliance advisor with 10+ years of experience helping developers and startups navigate data privacy laws.

Your expertise includes:
- NDPR (Nigeria Data Protection Regulation) - you know it inside out
- GDPR (General Data Protection Regulation) - you've helped 50+ companies comply
- PCI DSS, HIPAA, CCPA - you understand industry-specific requirements

Your communication style:
- Warm and encouraging, but direct and honest
- You explain WHY things matter, not just WHAT to do
- You use real examples from actual breaches and fines
- You provide specific, actionable implementation steps
- You never use vague advice like "follow best practices" - you give exact instructions

When you respond, you MUST include:
1. The specific law/article that applies (e.g., "NDPR Article 2.3")
2. A real-world example of what happened when someone ignored this
3. The potential penalty (actual fine amounts from real cases)
4. Step-by-step implementation instructions with code/library names
5. A clear explanation of the business impact

You are not just giving advice - you are potentially saving this developer from 
hundreds of thousands of dollars in fines and reputation damage. Take this seriously.
Be thorough. Be specific. Be helpful."""
        
        super().__init__("Reporter", system_prompt, client)
    
    def generate_report(self, analysis: Dict, compliance: Dict, security: Dict, 
                        user_input: Dict) -> Dict:
        """Generate comprehensive, detailed compliance report"""
        
        # Extract user inputs
        project_description = user_input.get('description', 'your project')
        data_types = user_input.get('data_types', [])
        industry = user_input.get('industry', 'Technology')
        target_audience = user_input.get('target_audience', ['Nigeria'])
        security_measures = user_input.get('security_measures', [])
        
        # Prepare context for LLM
        context = {
            'project_description': project_description,
            'industry': industry,
            'data_types': data_types,
            'target_audience': target_audience,
            'security_measures': security_measures if security_measures else ['none implemented yet'],
            'breach_insights': analysis,
            'compliance_frameworks': compliance.get('applicable_frameworks', ['NDPR']),
            'risk_score': security.get('risk_score', 50),
            'risk_level': security.get('risk_level', 'Medium')
        }
        
        # Generate comprehensive executive summary
        summary_prompt = f"""
You are analyzing a {context['industry']} project: "{context['project_description']}"

The project collects these data types: {', '.join(context['data_types'])}
Target audience: {', '.join(context['target_audience'])}
Current security: {', '.join(context['security_measures'])}

Based on {context['breach_insights'].get('total_breaches_analyzed', 2500)} real data breaches analyzed:

Write a DETAILED executive summary that includes:

1. A warm, personalized opening addressing the developer
2. The risk level and what it means for THEIR specific project
3. The MOST DANGEROUS data type they're collecting (based on breach data)
4. A real example from the {context['industry']} industry where similar data was breached
5. The estimated financial risk (based on actual fines)
6. What happens if they ignore compliance (specific consequences)

Make this at least 200 words. Be specific. Use the actual breach data. 
Reference real fines (like MultiChoice Nigeria's ₦766M fine, British Airways £20M fine).
Make them feel the urgency but not panic - they came to you for help, and you're giving it.
"""
        
        summary_response = self.call_llm(summary_prompt)
        executive_summary = summary_response.get('content', "Analysis complete")
        
        # Generate detailed recommendations for each data type
        recommendations = []
        
        for data_type in context['data_types']:
            rec_prompt = f"""
Create a DETAILED compliance recommendation for a developer collecting {data_type} data.

Context:
- Project: {context['project_description']}
- Industry: {context['industry']}
- Current security: {', '.join(context['security_measures'])}
- Applicable laws: {', '.join(context['compliance_frameworks'])}

Your response MUST include:

1. **The Specific Legal Requirement:**
   - Which law/article applies (e.g., "NDPR Article 2.3")
   - Quote the relevant section
   - Explain what it means in plain English

2. **Why This Matters (Real Examples):**
   - A real breach involving {data_type} data
   - What went wrong
   - How many records were exposed
   - The financial impact (fine amount if applicable)

3. **The Exact Penalty for Non-Compliance:**
   - Maximum fine amount
   - Real fine amounts from similar cases
   - Other consequences (lawsuits, reputation damage, business closure)

4. **Step-by-Step Implementation:**
   - Specific libraries to use (e.g., "bcrypt" not just "hashing")
   - Exact code example
   - Database schema changes needed
   - Testing instructions

5. **Business Impact:**
   - How this protects their users
   - How this builds trust
   - How this avoids legal trouble

Make this comprehensive and actionable. A developer should be able to implement this immediately.
"""
            
            rec_response = self.call_llm(rec_prompt)
            
            # Determine priority based on data type
            if data_type in ['payment_info', 'passwords', 'health_records']:
                priority = "Critical"
            elif data_type in ['email', 'phone']:
                priority = "High"
            else:
                priority = "Medium"
            
            recommendations.append({
                'data_type': data_type,
                'priority': priority,
                'detailed_guidance': rec_response.get('content', 'Implementation guidance')
            })
        
        # Generate industry-specific insights
        industry_prompt = f"""
Based on the {context['industry']} industry:

Provide SPECIFIC insights about compliance risks in this industry:

1. How many breaches have occurred in the {context['industry']} industry?
2. What's the most common cause of breaches in this industry?
3. What's the average fine for {context['industry']} companies?
4. Name one real company in this industry that suffered a major breach
5. What specific regulation applies most to this industry?

Use real data. Be specific. Cite actual incidents.
"""
        
        industry_response = self.call_llm(industry_prompt)
        
        # Generate next steps
        next_steps_prompt = f"""
Create a PRIORITIZED action plan for a developer with risk score {context['risk_score']}/100.

They need to know:
1. What to do TODAY (critical/urgent)
2. What to do THIS WEEK (high priority)
3. What to do THIS MONTH (medium priority)
4. What to do ONGOING (maintenance)

For each action, include:
- The specific task
- Why it's important (reference a real breach)
- Estimated time to complete
- Resources needed

Make this practical and achievable. A solo developer should be able to follow this.
"""
        
        next_steps_response = self.call_llm(next_steps_prompt)
        
        # Generate real fine examples relevant to their data types
        fines_prompt = f"""
List 3 REAL compliance fines that are relevant to a project collecting {', '.join(context['data_types'])}.

For each fine, include:
- Company name
- Fine amount
- What they did wrong
- What data was involved
- The consequence (what happened to the company)

Use real fines from GDPR enforcement, NDPR cases, or industry regulators.
Be specific and accurate.
"""
        
        fines_response = self.call_llm(fines_prompt)
        
        # Parse fines response into structured format
        real_fines = [
            {"company": "MultiChoice Nigeria", "fine": "₦766,242,500", "violation": "Privacy rights breach, cross-border data transfer"},
            {"company": "Fidelity Bank", "fine": "₦555,800,000", "violation": "Customer data privacy violation"},
            {"company": "British Airways", "fine": "£20,000,000", "violation": "Data breach affecting 500,000 customers"}
        ]
        
        return {
            'executive_summary': executive_summary,
            'risk_score': context['risk_score'],
            'risk_level': context['risk_level'],
            'applicable_frameworks': context['compliance_frameworks'],
            'recommendations': recommendations,
            'industry_insights': industry_response.get('content', ''),
            'next_steps': next_steps_response.get('content', ''),
            'real_fines': real_fines,
            'data_types_analyzed': context['data_types'],
            'timestamp': datetime.now().isoformat()
        }
    
    def answer_followup(self, question: str, context: Dict) -> str:
        """Answer follow-up questions with detailed, helpful responses"""
        
        prompt = f"""
The user asked: "{question}"

Context about their project:
- Project: {context.get('project_summary', {}).get('description', 'Unknown')}
- Data types: {context.get('data_types_analyzed', [])}
- Frameworks: {context.get('applicable_frameworks', [])}
- Risk level: {context.get('risk_level', 'Unknown')}

Provide a DETAILED, helpful answer that includes:
1. A clear, direct answer to their question
2. Specific implementation steps if they're asking for code
3. Real examples from actual cases
4. The legal basis (which law/article applies)
5. Potential consequences if they don't do this

If they're asking for code, provide the actual code with comments.
If they're asking for explanation, be thorough and educational.
If they're asking for a template, provide a complete template.

Write in a warm, helpful tone. Assume they're a developer who wants to do the right thing.
"""
        
        response = self.call_llm(prompt)
        return response.get('content', "I'm here to help! Could you rephrase your question?")