"""Anthropic Claude vision adapter."""
import base64
import json
import httpx

from ai.prompts import GARMENT_ANALYSIS_PROMPT
from .base import AIProviderError, BaseAIProvider
from .gemini import _strip_json_fences


class ClaudeProvider(BaseAIProvider):
    name = "claude"
    default_model = "claude-3-5-sonnet-latest"
    _url = "https://api.anthropic.com/v1/messages"

    def _headers(self) -> dict:
        return {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }

    def _handle_status(self, status_code: int) -> None:
        if status_code in (401, 403):
            raise AIProviderError("invalid_key", "Anthropic API key is invalid or unauthorized.")
        if status_code == 429:
            raise AIProviderError("quota_exceeded", "Anthropic rate limit or quota exceeded.")
        if status_code >= 500:
            raise AIProviderError("bad_output", f"Anthropic service error ({status_code}).")

    def describe_garment(self, image_bytes: bytes, mime: str) -> dict:
        payload = {
            "model": self.model,
            "max_tokens": 800,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": mime,
                                "data": base64.b64encode(image_bytes).decode("ascii"),
                            },
                        },
                        {"type": "text", "text": GARMENT_ANALYSIS_PROMPT},
                    ],
                }
            ],
        }
        try:
            resp = httpx.post(self._url, headers=self._headers(), json=payload, timeout=30.0)
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "Claude request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach Anthropic.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"Anthropic error ({resp.status_code}).")

        try:
            text = resp.json()["content"][0]["text"]
            return json.loads(_strip_json_fences(text))
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise AIProviderError("bad_output", "Claude returned malformed JSON.") from exc

    def test_connection(self) -> tuple[bool, str]:
        payload = {
            "model": self.model,
            "max_tokens": 16,
            "messages": [{"role": "user", "content": "Reply with OK."}],
        }
        try:
            resp = httpx.post(self._url, headers=self._headers(), json=payload, timeout=15.0)
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "Claude connection test timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach Anthropic.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"Anthropic error ({resp.status_code}).")
        return True, f"Claude ({self.model}) connected."
