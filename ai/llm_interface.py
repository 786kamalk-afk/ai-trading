from __future__ import annotations
import os
import httpx
import asyncio
import time
from typing import Protocol, runtime_checkable
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
env_path = Path(__file__).resolve().parent.parent / '.env'
load_dotenv(dotenv_path=env_path, override=True)

@runtime_checkable
class LLMInterface(Protocol):
    async def explain(self, prompt: str, max_tokens: int = 256) -> str: ...

class RuleBasedExplainer:
    async def explain(self, prompt: str, max_tokens: int = 256) -> str:
        p = prompt.lower()
        if "buy" in p or "enter" in p:
            return "Model signals BUY because momentum is positive and risk checks pass."
        if "sell" in p or "exit" in p:
            return "Model signals SELL because momentum faded and target reached."
        return "No strong textual explanation could be inferred from the prompt."

class DeepSeekAdapter:
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY", "sk-61e13b4e038349e781e0fe919ac962a9")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        self.base_url = "https://api.deepseek.com/v1"
        self.retry_count = 3
        self.timeout = 30

    async def explain(self, prompt: str, max_tokens: int = 256) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.1
        }
        
        for attempt in range(self.retry_count):
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=headers,
                        json=data,
                        timeout=self.timeout
                    )
                    
                    if response.status_code == 200:
                        return response.json()["choices"][0]["message"]["content"]
                    else:
                        print(f"DeepSeek API error: {response.status_code}")
                        await asyncio.sleep(1)
                        
            except Exception as e:
                print(f"DeepSeek attempt {attempt + 1} failed: {str(e)}")
                await asyncio.sleep(1)
        
        # Fallback to rule-based explainer
        rule_based = RuleBasedExplainer()
        return await rule_based.explain(prompt, max_tokens)

def get_llm_adapter() -> LLMInterface:
    provider = os.getenv("LLM_PROVIDER", "deepseek").lower()
    
    if provider == "deepseek":
        return DeepSeekAdapter()
    else:
        print(f"Unknown provider {provider}, using rule-based explainer")
        return RuleBasedExplainer()