import os
import requests
from dotenv import load_dotenv

# Charge les variables configurées dans le fichier .env
load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

def send_telegram_alert(job_title: str, budget: str, analysis: dict, job_url: str):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        raise ValueError("Les identifiants Telegram ne sont pas configurés dans le fichier .env")

    score = analysis.get("score", 0)
    verdict = analysis.get("verdict", "N/A")
    primary_skill = analysis.get("primary_skill", "N/A")
    
    pros = "\n".join([f"• {p}" for p in analysis.get("pros", [])])
    risks = "\n".join([f"• {r}" for r in analysis.get("risks", [])])
    edge = analysis.get("automation_edge", "N/A")
    action_plan = "\n".join([f"• {a}" for a in analysis.get("action_plan", [])])

    message = (
        f"🚨 *NOUVELLE OPPORTUNITÉ UPWORK*\n\n"
        f"📊 *JOB EVALUATION: {job_title}*\n\n"
        f"• *Score:* {score}/10\n"
        f"• *Verdict:* {verdict}\n"
        f"• *Primary Skill:* {primary_skill}\n\n"
        f"🔍 *Analysis:*\n"
        f"*Pros:*\n{pros}\n"
        f"*Risks/Red Flags:*\n{risks}\n"
        f"*Automation Edge:* {edge}\n\n"
        f"💡 *Strategy / Action Plan:*\n{action_plan}\n\n"
        f"🔗 [Voir l'annonce sur Upwork]({job_url})"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": False
    }

    response = requests.post(url, json=payload, timeout=10)
    response.raise_for_status()