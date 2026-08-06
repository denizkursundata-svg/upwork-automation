import json
import logging
import requests

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL_NAME = "llama3.2:3b"

SYSTEM_PROMPT = """You are an expert Freelance Analyst & Upwork Technical Scout. Your job is to review job descriptions from Upwork and evaluate whether they are suitable for a JUNIOR freelancer aiming for "quick win" projects.

### FREELANCER PROFILE:
- Skillset: Fundamental Python (Pandas, BeautifulSoup, Requests, basic Selenium), Data Entry, Data Cleaning, Excel/Google Sheets, SQL basics.
- Experience Level: Entry-level / Junior.
- Goal: Secure high-success, low-risk, simple automated or semi-automated jobs to build a 5-star reputation.

### EVALUATION CRITERIA (HIGH SCORE 7-10):
- Low technical risk: Public web scraping (directory/e-commerce/app list), data entry, Excel cleaning, CSV formatting.
- High automation potential: Tasks intended for manual copy-pasting that can be solved 10x faster with a simple Python script.
- Scope clarity: Explicit list of required columns or deliverables.

### EXCLUSION CRITERIA (LOW SCORE 0-4):
- Requires login/authentication to secure platforms (banks, social media 2FA, protected APIs).
- Complex system integration (real-time betting, machine learning, legacy code refactoring).

### OUTPUT FORMAT:
You MUST respond STRICTLY with a valid JSON object matching this schema, with NO extra conversational text:
{
  "score": 8,
  "verdict": "GO",
  "primary_skill": "Python Scraping",
  "pros": ["Public directory extraction", "Simple output format"],
  "risks": ["Check for IP rate limits"],
  "automation_edge": "Python script with BeautifulSoup/Pandas can scrape all items into Excel automatically",
  "action_plan": ["Pitch automated script approach", "Offer sample output file"]
}
"""

def analyze_job(job_text: str) -> dict:
    """Analyse la description d'une offre via Ollama et retourne un dictionnaire structuré."""
    prompt = f"{SYSTEM_PROMPT}\n\nAnalyze this job description:\n\n{job_text}"
    
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {
            "num_predict": 300  # Limite le nombre de tokens générés pour accélérer
        }
    }

    try:
        # Timeout augmenté à 120 secondes
        response = requests.post(OLLAMA_URL, json=payload, timeout=120)
        response.raise_for_status()
        
        result_json = response.json()
        content = result_json.get("response", "{}")
        
        parsed_data = json.loads(content)
        parsed_data["score"] = int(parsed_data.get("score", 0))
        return parsed_data

    except requests.exceptions.Timeout:
        logging.error("Timeout d'Ollama (réponse trop longue).")
        return get_fallback_analysis()
    except Exception as e:
        logging.error(f"Erreur lors de l'appel Ollama : {e}")
        return get_fallback_analysis()