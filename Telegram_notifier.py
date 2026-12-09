import os
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_alert(job_title: str, budget: str, analysis: dict, job_url: str) -> None:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise ValueError("TELEGRAM_BOT_TOKEN et TELEGRAM_CHAT_ID doivent être configurés dans .env.")

    parsed_url = urlparse(job_url)
    if parsed_url.scheme != "https" or parsed_url.hostname != "www.upwork.com":
        raise ValueError("L'URL de l'annonce doit être une URL HTTPS Upwork valide.")

    def clean(value, limit=500):
        return str(value if value is not None else "N/A").replace("\r", " ").replace("\n", " ")[:limit]

    def list_text(key):
        values = analysis.get(key, [])
        if not isinstance(values, list):
            return "• N/A"
        return "\n".join(f"• {clean(item)}" for item in values[:8]) or "• N/A"

    message = (
        "🚨 NOUVELLE OPPORTUNITÉ UPWORK\n\n"
        f"JOB : {clean(job_title, 250)}\n"
        f"BUDGET : {clean(budget, 100)}\n"
        f"SCORE : {clean(analysis.get('score', 0), 10)}/10\n"
        f"VERDICT : {clean(analysis.get('verdict', 'REVIEW'), 30)}\n"
        f"COMPÉTENCE : {clean(analysis.get('primary_skill', 'Unknown'), 150)}\n\n"
        f"POINTS POSITIFS :\n{list_text('pros')}\n\n"
        f"RISQUES :\n{list_text('risks')}\n\n"
        f"AVANTAGE AUTOMATISATION :\n{clean(analysis.get('automation_edge', 'N/A'))}\n\n"
        f"PLAN D'ACTION :\n{list_text('action_plan')}\n\n"
        f"Annonce : {job_url}"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    response = requests.post(
        url,
        json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "disable_web_page_preview": False,
        },
        timeout=15,
    )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("ok"):
        raise RuntimeError(f"Telegram a refusé le message : {payload}")
