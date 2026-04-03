"""Main entry point for Compliance Copilot"""

import os
from openai import AzureOpenAI
from dotenv import load_dotenv

from orchestrator.compliance_orchestrator import ComplianceOrchestrator
from config import AZURE_OPENAI_ENDPOINT, AZURE_OPENAI_KEY, AZURE_OPENAI_API_VERSION

load_dotenv()

def get_user_input():
    """Get project information from user"""
    
    print("\n" + "="*60)
    print("📝 Tell me about your project")
    print("="*60)
    
    description = input("\nWhat are you building? (e.g., 'a student chatbot'): ")
    
    industry = input("\nWhat industry? (Technology, Healthcare, Finance, Education, etc.): ")
    
    data_input = input("\nWhat data do you collect? (comma-separated, e.g., email, phone, payment): ")
    data_types = [dt.strip().lower() for dt in data_input.split(',') if dt.strip()]
    
    audience_input = input("\nWhere are your users? (comma-separated, e.g., Nigeria, EU, Global): ")
    target_audience = [loc.strip() for loc in audience_input.split(',') if loc.strip()]
    
    user_location = input("\nWhere are you based? (Nigeria, EU, etc.): ")
    
    has_security = input("\nHave you implemented any security measures? (y/n): ").lower() == 'y'
    security_measures = []
    if has_security:
        measures = input("   What measures? (e.g., encryption, consent, privacy_policy): ")
        security_measures = [m.strip().lower() for m in measures.split(',') if m.strip()]
    
    return {
        'description': description,
        'industry': industry,
        'data_types': data_types,
        'target_audience': target_audience,
        'user_location': user_location,
        'security_measures': security_measures
    }

def interactive_mode(orchestrator):
    """Interactive mode for follow-up questions"""
    
    print("\n" + "="*60)
    print("💬 Interactive Mode - Ask me anything!")
    print("   Type 'exit' to quit, 'code' for code help, 'policy' for privacy policy")
    print("="*60)
    
    while True:
        question = input("\n❓ Your question: ").strip()
        
        if question.lower() in ['exit', 'quit', 'done']:
            print("\n👋 Thanks for using Compliance Copilot! Stay secure!")
            break
        
        if question.lower() == 'code':
            print("\n💻 Which recommendation would you like code for?")
            print("   Options: encryption, consent, passwords, payment")
            topic = input("   Topic: ").strip()
            if topic:
                response = orchestrator.answer_question(f"Show me code for {topic} implementation")
                print(f"\n{response}")
            continue
        
        if question.lower() == 'policy':
            response = orchestrator.answer_question("Help me create a privacy policy template")
            print(f"\n{response}")
            continue
        
        response = orchestrator.answer_question(question)
        print(f"\n{response}")

def main():
    """Main execution"""
    
    print("="*60)
    print("🛡️  AI Compliance & Security Copilot")
    print("   Your friendly guide to building compliant software")
    print("="*60)
    
    # Check Azure credentials
    if not AZURE_OPENAI_ENDPOINT or not AZURE_OPENAI_KEY:
        print("\n❌ Error: Azure OpenAI credentials not found!")
        print("   Please set AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_KEY in .env file")
        print("\n   Get your credentials from Azure Portal → Azure OpenAI Service")
        return
    
    # Initialize Azure OpenAI client
    print("\n🔌 Connecting to Azure OpenAI...")
    client = AzureOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        api_key=AZURE_OPENAI_KEY,
        api_version=AZURE_OPENAI_API_VERSION
    )
    print("   ✅ Connected!")
    
    # Initialize orchestrator
    orchestrator = ComplianceOrchestrator(client)
    
    # Get user input
    user_input = get_user_input()
    
    # Run analysis
    results = orchestrator.run_sequential_pipeline(user_input)
    
    # Generate outputs
    orchestrator.generate_outputs()
    
    # Print summary
    orchestrator.print_summary()
    
    # Interactive mode
    interactive_mode(orchestrator)

if __name__ == "__main__":
    main()