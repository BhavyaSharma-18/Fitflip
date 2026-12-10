"""Google Gemini vision adapter."""
import base64
import json
import httpx

from ai.prompts import GARMENT_ANALYSIS_PROMPT
from .base import AIProviderError, BaseAIProvider


def _strip_json_fences(text: str) -> str:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return cleaned


class GeminiProvider(BaseAIProvider):
    name = "gemini"
    default_model = "gemini-2.5-flash"
    _base_url = "https://generativelanguage.googleapis.com/v1beta/models"

    def _handle_status(self, status_code: int) -> None:
        if status_code in (400, 401, 403):
            raise AIProviderError("invalid_key", "Gemini API key is invalid or unauthorized.")
        if status_code == 429:
            raise AIProviderError("quota_exceeded", "Gemini rate limit or quota exceeded.")
        if status_code >= 500:
            raise AIProviderError("bad_output", f"Gemini service error ({status_code}).")

    def describe_garment(self, image_bytes: bytes, mime: str) -> dict:
        url = f"{self._base_url}/{self.model}:generateContent"
        payload = {
            "contents": [
                {
                    "parts": [
                        {"text": GARMENT_ANALYSIS_PROMPT},
                        {
                            "inline_data": {
                                "mime_type": mime,
                                "data": base64.b64encode(image_bytes).decode("ascii"),
                            }
                        },
                    ]
                }
            ],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.1},
        }
        try:
            resp = httpx.post(
                url,
                params={"key": self.api_key},
                json=payload,
                timeout=30.0,
            )
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "Gemini request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach Gemini.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"Gemini error ({resp.status_code}).")

        try:
            body = resp.json()
            text = body["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(_strip_json_fences(text))
        except (KeyError, IndexError, ValueError, TypeError) as exc:
            raise AIProviderError("bad_output", "Gemini returned malformed JSON.") from exc

    def test_connection(self) -> tuple[bool, str]:
        url = f"{self._base_url}/{self.model}:generateContent"
        payload = {"contents": [{"parts": [{"text": "Reply with OK."}]}]}
        try:
            resp = httpx.post(url, params={"key": self.api_key}, json=payload, timeout=15.0)
        except httpx.TimeoutException as exc:
            raise AIProviderError("timeout", "Gemini connection test timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError("bad_output", "Could not reach Gemini.") from exc

        if resp.status_code != 200:
            self._handle_status(resp.status_code)
            raise AIProviderError("bad_output", f"Gemini error ({resp.status_code}).")
        return True, f"Gemini ({self.model}) connected."
