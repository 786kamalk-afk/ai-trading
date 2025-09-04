import pytest
import os

@pytest.mark.asyncio
async def test_deepseek():
    """Test DeepSeek adapter async"""
    from ai import deepseek_adapter
    response = await deepseek_adapter.ask("Market trend?")
    assert isinstance(response, str)
    assert len(response) > 0


@pytest.mark.asyncio
async def test_llm_adapter():
    """Test generic LLM adapter async"""
    from ai import llm_adapter
    response = await llm_adapter.ask("Hello world")
    assert isinstance(response, str)
    assert "Hello" in response
