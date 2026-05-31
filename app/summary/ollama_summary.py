from __future__ import annotations

import json
import urllib.error
import urllib.request


def generate_summary(transcript: str, model: str = "qwen2.5:7b") -> tuple[bool, str]:
    if not transcript.strip():
        return False, "No transcript text was available to summarize."
    prompt = (
        "Summarize this video transcript into: key ideas, action items, "
        "important terms, and concise study notes.\n\n" + transcript
    )
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode("utf-8")
    request = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
        return True, data.get("response", "").strip() or "Ollama returned an empty summary."
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return False, f"Summary skipped because local Ollama was unavailable: {exc}"

