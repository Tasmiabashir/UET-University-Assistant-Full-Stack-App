"""
Configuration - loads environment variables and shared settings.
"""

import os
from dotenv import load_dotenv

load_dotenv()  # reads a local .env file if present

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY", "")
PDF_PATH = os.getenv("PDF_PATH", "UET-Rules-Regulations-and-fee.pdf")

os.environ["GROQ_API_KEY"] = GROQ_API_KEY
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_API_KEY"] = LANGCHAIN_API_KEY
os.environ["LANGCHAIN_PROJECT"] = "UET-University-Assistant"

# Allowed origin for the Streamlit frontend to call this API from
CORS_ORIGINS = ["http://localhost:8501"]
