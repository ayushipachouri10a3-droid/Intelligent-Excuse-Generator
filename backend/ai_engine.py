import os
import json
import urllib.request
import urllib.error
import logging

logger = logging.getLogger(__name__)

def call_gemini_api(prompt: str, api_key: str = None) -> str | None:
    """
    Direct HTTPS call to Google Gemini REST API.
    Returns response text or None if unconfigured / failed.
    """
    key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return None

    # Use gemini-2.5-flash or gemini-1.5-flash
    model = os.getenv("AI_MODEL", "gemini-2.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1000
        }
    }

    try:
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data_bytes,
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=8) as response:
            if response.status == 200:
                result = json.loads(response.read().decode("utf-8"))
                candidates = result.get("candidates", [])
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts", [])
                    if parts:
                        return parts[0].get("text", "")
    except Exception as e:
        logger.warning(f"Gemini API request failed, falling back to offline engine: {e}")
        return None

    return None

def generate_with_llm(situation: str, context: str, tone: str, language: str, length: str, format_type: str, strength: str):
    """
    Attempts to generate 3 structured variations using Gemini LLM.
    Returns list of dicts: [{"label": "...", "text": "...", "badge": "..."}, ...] or None.
    """
    prompt = f"""You are ExcuseIQ, an expert communication assistant. Generate 3 distinct, context-aware, realistic, and respectful responses/explanations for the following situation.

Situation: {situation}
User's context/details: {context}
Tone: {tone}
Language: {language} (respond entirely in {language}, using authentic natural phrasing for {language})
Desired Length: {length}
Output Format: {format_type}
Strength Level: {strength}

Rules:
1. Ground the explanation strictly in the user's details without hallucinating fake tragedies.
2. Provide exactly three variations:
   - Variation 1: Simple & Natural (direct, honest, everyday)
   - Variation 2: Professional & Polite (respectful, diplomatic, structured)
   - Variation 3: Creative & Friendly (warm, engaging, reassuring)
3. If format is 'Email', include a relevant 'Subject:' line. If 'Formal Letter', include formal salutations.

Return strictly a valid JSON object matching this schema:
{{
  "variations": [
    {{"label": "Simple & Natural", "text": "...", "badge": "Natural"}},
    {{"label": "Professional & Polite", "text": "...", "badge": "Diplomatic"}},
    {{"label": "Creative & Friendly", "text": "...", "badge": "Warm"}}
  ]
}}
Do not enclose in markdown code blocks if possible, or return strictly json.
"""
    raw = call_gemini_api(prompt)
    if not raw:
        return None

    try:
        # Strip code fences if present
        clean = raw.strip()
        if clean.startswith("```"):
            clean = clean.split("\n", 1)[1]
            if clean.endswith("```"):
                clean = clean.rsplit("```", 1)[0]
        clean = clean.strip()
        parsed = json.loads(clean)
        variations = parsed.get("variations", [])
        if len(variations) >= 3:
            return variations[:3]
    except Exception as e:
        logger.warning(f"Failed to parse LLM JSON response: {e}")

    return None
