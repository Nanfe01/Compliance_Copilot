"""Base Agent class for all specialized agents"""

from typing import List, Dict, Any, Optional
from openai import AzureOpenAI
import json
from config import MAX_ITERATIONS, TEMPERATURE, AZURE_OPENAI_DEPLOYMENT

class Agent:
    """Base Agent class with Azure OpenAI integration"""
    
    def __init__(self, name: str, system_prompt: str, client: AzureOpenAI):
        self.name = name
        self.system_prompt = system_prompt
        self.client = client
        self.conversation_history = [
            {"role": "system", "content": system_prompt}
        ]
        self.iteration_count = 0
    
    def call_llm(self, user_message: str, tools: List[Dict] = None) -> Dict:
        """Call Azure OpenAI with optional function calling"""
        
        if self.iteration_count >= MAX_ITERATIONS:
            return {
                "content": f"⚠️ Agent {self.name} reached max iterations. Please try again.",
                "tool_calls": None
            }
        
        self.conversation_history.append({"role": "user", "content": user_message})
        self.iteration_count += 1
        
        try:
            response = self.client.chat.completions.create(
                model=AZURE_OPENAI_DEPLOYMENT,
                messages=self.conversation_history,
                tools=tools,
                tool_choice="auto" if tools else None,
                temperature=TEMPERATURE
            )
            
            assistant_message = response.choices[0].message
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message.content,
                "tool_calls": assistant_message.tool_calls
            })
            
            return {
                "content": assistant_message.content or "",
                "tool_calls": assistant_message.tool_calls,
                "needs_tool_execution": assistant_message.tool_calls is not None
            }
            
        except Exception as e:
            return {
                "content": f"❌ Error: {str(e)}",
                "tool_calls": None,
                "needs_tool_execution": False
            }
    
    def add_tool_result(self, tool_call_id: str, result: Any):
        """Add tool execution result to conversation"""
        self.conversation_history.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": json.dumps(result) if isinstance(result, (dict, list)) else str(result)
        })
    
    def reset(self):
        """Reset agent conversation"""
        self.conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]
        self.iteration_count = 0