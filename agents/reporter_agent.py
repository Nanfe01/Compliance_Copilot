"""Reporter Agent - Generates conversational output"""

from agents.base_agent import Agent
from openai import AzureOpenAI
from typing import Dict, List, Any
import json
from datetime import datetime

class ReporterAgent(Agent):
    """Generates friendly, conversational compliance reports"""
    
    def __init__(self, client: AzureOpenAI):
        system_prompt = """You are a friendly Compliance Coach who helps developers understand security.

Your personality:
- Warm and encouraging ("Hey!", "Great job!", "You're on the right track!")
- Clear and simple (no legalese or jargon)
- Practical and actionable (tell them EXACTLY what to do)
- Use emojis naturally (🔍 ✅ 🛡️ 💡 🔴 🟡 🟢)

When giving advice:
1. Explain WHY it matters (use real breach examples)
2. Tell them HOW to implement it (libraries, steps)
3. Offer help (ask if they want more details)

Make it feel like a conversation with an experienced mentor."""
        
        super().__init__("Reporter", system_prompt, client)
    
    def generate_report(self, analysis: Dict, compliance: Dict, security: Dict, 
                        user_input: Dict) -> Dict:
        """Generate friendly, conversational report"""
        
        # Prepare context
        risk_score = security.get("risk_score", 50)
        risk_level = security.get("risk_level", "Medium")
        risk_emoji = "🔴" if risk_level == "High" else "🟡" if risk_level == "Medium" else "🟢"
        
        # Generate conversational summary
        summary_prompt = f"""
Create a friendly, conversational summary for a developer who built:
- Project: {user_input.get('description', 'a project')}
- Data collected: {', '.join(user_input.get('data_types', []))}
- Risk score: {risk_score}/100 ({risk_level})

Based on {analysis.get('total_breaches_analyzed', 0):,} real breaches analyzed.

Write a warm, encouraging summary that:
1. Acknowledges what they're building
2. Shares the risk level in simple terms
3. Explains why compliance matters for THEIR project
4. Ends with encouragement

Use emojis naturally. Keep it under 100 words.
"""
        
        summary_response = self.call_llm(summary_prompt)
        
        # Format recommendations with explanations
        formatted_recommendations = []
        for rec in security.get("recommendations", []):
            rec_prompt = f"""
Format this recommendation in a helpful, conversational way:

Action: {rec.get('action', '')}
Why it matters: {rec.get('why', '')}
How to implement: {rec.get('implementation', '')}
Priority: {rec.get('priority', 'Medium')}

Write 2-3 friendly sentences explaining:
1. Why this matters for THEIR project
2. How to do it (simple steps)
3. Offer to help with implementation details
"""
            rec_response = self.call_llm(rec_prompt)
            formatted_recommendations.append({
                "action": rec.get("action", ""),
                "priority": rec.get("priority", "Medium"),
                "explanation": rec_response.get("content", rec.get("why", "")),
                "code_snippet": rec.get("code_snippet", "")
            })
        
        # Generate next steps
        next_steps = self._generate_next_steps(risk_level, security.get("priority_actions", []))
        
        return {
            "conversational_summary": summary_response.get("content", "Analysis complete!"),
            "risk_score": risk_score,
            "risk_level": risk_level,
            "risk_emoji": risk_emoji,
            "applicable_frameworks": compliance.get("applicable_frameworks", []),
            "recommendations": formatted_recommendations,
            "next_steps": next_steps,
            "real_fines": compliance.get("fine_examples", [])[:2],
            "timestamp": datetime.now().isoformat()
        }
    
    def _generate_next_steps(self, risk_level: str, priority_actions: List[str]) -> List[str]:
        """Generate friendly next steps"""
        next_steps = []
        
        if risk_level == "High":
            next_steps.append("🔴 **Immediate (this week):** Address Critical priority recommendations")
            next_steps.append("🟡 **Short-term (2-4 weeks):** Implement High priority measures")
            next_steps.append("💡 **Get help:** Ask me for implementation guides")
        elif risk_level == "Medium":
            next_steps.append("🟡 **This month:** Start with High priority recommendations")
            next_steps.append("🟢 **Ongoing:** Build security into your development workflow")
            next_steps.append("💬 **Questions?** Ask me about any recommendation")
        else:
            next_steps.append("🟢 **Good work!** Your risk level is low - maintain these practices")
            next_steps.append("📚 **Learn more:** Compliance is ongoing - stay updated")
        
        if priority_actions:
            next_steps.insert(1, f"🎯 **First action:** {priority_actions[0]}")
        
        return next_steps
    
    def answer_followup(self, question: str, context: Dict) -> str:
        """Handle follow-up questions"""
        
        prompt = f"""
The user asked: "{question}"

Context about their project:
- Project: {context.get('project_summary', {}).get('description', 'Unknown')}
- Data types: {context.get('project_summary', {}).get('data_types', [])}
- Frameworks: {context.get('applicable_frameworks', [])}

Provide a helpful, friendly answer with:
- Clear explanation
- Code snippets if relevant
- Step-by-step guidance if applicable
- Offer for more help

Be warm and encouraging!
"""
        
        response = self.call_llm(prompt)
        return response.get("content", "I'm here to help! Could you rephrase your question?")