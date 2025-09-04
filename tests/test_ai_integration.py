import pytest
from ai.llm_adapter import LLMAdapter
from models.account import AccountSnapshot

@pytest.mark.asyncio
async def test_llm_adapter_with_account():
    snapshot = AccountSnapshot(balance=10000.0, positions={"AAPL": 10, "TSLA": 5})
    response = await LLMAdapter.analyze_account(snapshot)
    assert isinstance(response, str)
    assert "AAPL" in response or "TSLA" in response
