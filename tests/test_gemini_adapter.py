import pytest
from ai import gemini_adapter
import os

@pytest.mark.asyncio
async def test_gemini_basic_response():
    api_key = os.getenv("GEMINI_API_KEY")
    assert api_key is not None, "⚠️ GEMINI_API_KEY missing in .env"
    response = await gemini_adapter.ask("Hello Gemini, how are markets today?")
    assert isinstance(response, str)
    assert len(response) > 0
