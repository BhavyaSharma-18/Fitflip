"""OpenAI vision adapter."""
import base64
import json
import httpx

from ai.prompts import GARMENT_ANALYSIS_PROMPT
from .base import AIProviderError, BaseAIProvider
from .gemini import _strip_json_fences


class OpenAIProvider(BaseAIProvider):
    name = "openai"
    default_model = "gpt-4o-mini"
    _url = "https://api.openai.com/v1/chat/completions"

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def _handle_status(self, status_code: int) -> None:
        if status_code in (401, 403):
            raise AIProviderError("invalid_key", "OpenAI API key is invalid or unauthorized.")
        if status_code == 429:
            raise AIProviderError("quota_exceeded", "OpenAI rate limit or quota exceeded.")
        if status_code >= 500:
            raise AIProviderError("bad_output", f"OpenAI service error ({status_code}).")

    def describe_garment(self, image_bytes: bytes, mime: str) -> dict:
        b64 = base64.b64encode(image_bytes).decode("ascii")
        payload = {
            "model": self.model,
            "response_format": {"type": "json_object"},
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": GARMENT_ANALYSIS_PROMPT},
                        {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
                    ],
                }
            ],
            "max_tokens": 800,
        }
        try:
            resp = httpx.post(self._url, headers=self._headers(), json=payload, timeout=30.0)
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "OpenAI request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach OpenAI.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"OpenAI error ({resp.status_code}).")

        try:
            text = resp.json()["choices"][0]["message"]["content"]
            return json.loads(_strip_json_fences(text))
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise AIProviderError("bad_output", "OpenAI returned malformed JSON.") from exc

    def test_connection(self) -> tuple[bool, str]:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": "Reply with OK."}],
            "max_tokens": 8,
        }
        try:
            resp = httpx.post(self._url, headers=self._headers(), json=payload, timeout=15.0)
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "OpenAI connection test timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach OpenAI.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"OpenAI error ({resp.status_code}).")
        return True, f"OpenAI ({self.model}) connected."
