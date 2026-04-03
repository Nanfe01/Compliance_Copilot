"""Configuration file for Compliance Copilot"""

import os
from dotenv import load_dotenv

load_dotenv()

# Azure OpenAI
AZURE_OPENAI_ENDPOINT = os.getenv("your_azure_endpoint_here")
AZURE_OPENAI_KEY      = os.getenv("your_api_key_here", "")
AZURE_OPENAI_DEPLOYMENT      = os.getenv("AZURE_DEPLOYMENT", "gpt-4o")
AZURE_OPENAI_API_VERSION    = os.getenv("AZURE_API_VERSION", "2024-02-15-preview")


# GitHub (optional)
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", None)

# Agent settings
MAX_ITERATIONS = 5
TEMPERATURE = 0.7

# Data paths
DATA_DIR = "data"
BREACH_DATA_PATH = os.path.join(DATA_DIR, "Data_Breaches.csv")
FINES_DATA_PATH = os.path.join(DATA_DIR, "all_fines.csv")

# Output paths
OUTPUT_DIR = "outputs"
REPORT_PATH = os.path.join(OUTPUT_DIR, "compliance_report.json")
VISUALIZATION_PATH = os.path.join(OUTPUT_DIR, "visualization.png")

# Create directories
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)