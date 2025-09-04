import os
import google.generativeai as genai
import asyncio
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Get API key
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("⚠️ GEMINI_API_KEY not set in .env file")

# Configure Gemini
genai.configure(api_key=API_KEY)

# Async wrapper
async def ask(prompt: str) -> str:
    """Send a prompt to Gemini and return response text."""
    try:
        loop = asyncio.get_event_loop()
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = await loop.run_in_executor(None, lambda: model.generate_content(prompt))
        return response.text.strip() if response and response.text else "⚠️ Empty response"
    except Exception as e:
        return f"❌ Gemini error: {e}"
