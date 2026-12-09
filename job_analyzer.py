import json
import logging
from typing import Any

import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

SYSTEM_PROMPT = """You are an analyst evaluating freelance job descriptions for a junior Python freelancer.
Assess technical fit, scope clarity, delivery risk and likely effort. Be conservative: uncertainty must lower the score.
Return only a JSON object with these fields:
{
  "score": 0,
  "verdict": "REVIEW",
  "primary_skill": "Unknown",
  "pros": [],
  "risks": [],
  "automation_edge": "Unknown",
  "action_plan": []
}
The score must be an integer from 0 to 10. Use verdict GO only when the offer is clearly suitable, NO-GO when unsuitable, and REVIEW when important information is missing.
"""

def review_fallback(reason: str = "Analyse indisponible") -> dict[str, Any]:
    """Fail closed: an unavailable AI analysis must never qualify a job."""
    return {
        "score": 0,
        "verdict": "REVIEW",
        "primary_skill": "Unknown",
        "pros": [],
        "risks": [reason],
        "automation_edge": "Analyse manuelle nécessaire",
        "action_plan": ["Consulter l'annonce manuellement avant toute candidature"],
    }


def _validate_analysis(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("La réponse du modèle n'est pas un objet JSON.")

    score = data.get("score")
    if isinstance(score, bool) or not isinstance(score, (int, float)):
        raise ValueError("Le score doit être numérique.")
    score = int(score)
    if not 0 <= score <= 10:
        raise ValueError("Le score doit être compris entre 0 et 10.")

    verdict = str(data.get("verdict", "REVIEW")).upper()
    if verdict not in {"GO", "NO-GO", "REVIEW"}:
        verdict = "REVIEW"

    def as_text_list(value: Any) -> list[str]:
        if not isinstance(value, list):
            return []
        return [str(item)[:500] for item in value[:10]]

    return {
        "score": score,
        "verdict": verdict,
        "primary_skill": str(data.get("primary_skill", "Unknown"))[:200],
        "pros": as_text_list(data.get("pros")),
        "risks": as_text_list(data.get("risks")),
        "automation_edge": str(data.get("automation_edge", "Unknown"))[:1000],
        "action_plan": as_text_list(data.get("action_plan")),
    }


def analyze_job(job_text: str) -> dict[str, Any]:
    """Analyse une offre avec Ollama et valide strictement le résultat JSON."""
    if not job_text or not job_text.strip():
        return review_fallback("Description d'offre vide.")

    payload = {
        "model": MODEL_NAME,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Analyse cette offre :\n\n{job_text}"},
        ],
        "format": "json",
        "stream": False,
        "options": {"num_predict": 400},
    }

    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        result = response.json()
        content = result.get("message", {}).get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("Ollama n'a pas retourné de contenu.")
        return _validate_analysis(json.loads(content))
    except (requests.RequestException, ValueError, TypeError, json.JSONDecodeError) as exc:
        logging.error("Analyse Ollama indisponible ou invalide : %s", exc)
        return review_fallback(f"Analyse IA indisponible : {exc}")
