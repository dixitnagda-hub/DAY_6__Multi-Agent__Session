import os
import httpx
from openai import AsyncOpenAI

from dotenv import load_dotenv

load_dotenv()

class LLMService:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY not found in environment variables.")
        self.base_url = "https://openrouter.ai/api/v1"
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
        )

    async def get_response(self, prompt: str, system_prompt: str = "You are a helpful assistant.", model: str = "google/gemini-2.0-flash-001"):
        """
        Sends a prompt to the LLM and returns the text response.
        """
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                extra_headers={
                    "HTTP-Referer": "https://github.com/antigravity", # Optional
                    "X-Title": "Multi-Agent Token Optimizer", # Optional
                }
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error calling LLM: {str(e)}"
