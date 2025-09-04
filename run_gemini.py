import asyncio
from ai import gemini_adapter

async def main():
    response = await gemini_adapter.ask("Give me stock market trading advice.")
    print("Gemini Response:\n", response)

if __name__ == "__main__":
    asyncio.run(main())
