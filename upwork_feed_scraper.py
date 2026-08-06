import os
import time
import shutil
import logging
import tempfile
import subprocess
from bs4 import BeautifulSoup
import undetected_chromedriver as uc
from job_analyzer import analyze_job
from Telegram_notifier import send_telegram_alert

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("scraper.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

SEARCH_URL = "https://www.upwork.com/nx/search/jobs/?q=python%20scraping&sort=recency"

KEYWORDS_WHITELIST = [
    "scrape", "scraping", "playwright", "beautifulsoup", "selenium",
    "pandas", "csv", "excel", "cleaning", "etl", "script", "automation", "api"
]

seen_job_ids = set()

def kill_chrome_processes():
    """Ferme radicalement tous les processus Chrome orphelins."""
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "chrome.exe", "/T"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def contains_target_keywords(text: str) -> bool:
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in KEYWORDS_WHITELIST)

def get_chrome_executable():
    playwright_chrome = r"C:\Users\deniz\AppData\Local\ms-playwright\chromium-1234\chrome-win64\chrome.exe"
    if os.path.isfile(playwright_chrome):
        return playwright_chrome
    
    base_dir = os.path.expandvars(r"%LOCALAPPDATA%\ms-playwright")
    if os.path.exists(base_dir):
        for root, _, files in os.walk(base_dir):
            if "chrome.exe" in files:
                return os.path.join(root, "chrome.exe")
    return None

def fetch_and_process_jobs():
    logging.info("Vérification des nouvelles offres Upwork...")
    
    kill_chrome_processes()
    time.sleep(2)

    chrome_bin = get_chrome_executable()
    if not chrome_bin:
        logging.error("Exécutable Chrome introuvable.")
        return

    # Utilisation d'un dossier temporaire dynamique pour garantir une session vierge
    user_data_dir = tempfile.mkdtemp(prefix="uc_session_")

    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-popup-blocking")
    options.add_argument("--no-first-run")
    options.add_argument("--no-service-autorun")
    options.add_argument("--password-store=basic")

    driver = None
    try:
        driver = uc.Chrome(
            options=options,
            browser_executable_path=chrome_bin,
            user_data_dir=user_data_dir,
            use_subprocess=True
        )
        
        driver.get(SEARCH_URL)
        time.sleep(6)

        if "Just a moment..." in driver.title or "Verify you are human" in driver.page_source:
            logging.warning("Vérification Cloudflare détectée. Attente...")
            time.sleep(12)

        driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 3);")
        time.sleep(3)

        html_content = driver.page_source
        soup = BeautifulSoup(html_content, "html.parser")

        job_cards = (
            soup.select("[data-test='JobTile']") or 
            soup.find_all("article") or 
            soup.select("section.up-card-section") or 
            soup.select("[data-test='job-tile-list'] > div")
        )

        if not job_cards:
            logging.info("Aucune nouvelle offre détectée sur cette session.")
            return

        logging.info(f"{len(job_cards)} cartes d'offres détectées.")

        for card in job_cards:
            title_elem = (
                card.select_one("[data-test='job-tile-title-link']") or 
                card.find("h2") or 
                card.find("h3") or 
                card.select_one("a.up-n-link")
            )
            link_elem = card.find("a", href=True)
            summary_elem = (
                card.select_one("[data-test='JobDescription']") or 
                card.select_one("[data-test='job-description']") or 
                card.find("p") or 
                card
            )

            if not title_elem or not link_elem:
                continue

            title = title_elem.get_text(strip=True)
            relative_link = link_elem['href']
            
            if not ("/jobs/" in relative_link or "/nx/search/jobs/details/" in relative_link):
                continue

            link = f"https://www.upwork.com{relative_link}" if relative_link.startswith("/") else relative_link
            summary = summary_elem.get_text(strip=True)

            job_id = relative_link.split("_")[-1].replace("/", "") if "_" in relative_link else relative_link

            if job_id in seen_job_ids:
                continue

            seen_job_ids.add(job_id)

            combined_text = f"{title} {summary}"
            if not contains_target_keywords(combined_text):
                continue

            logging.info(f"Offre qualifiée détectée : {title}")

            full_context = f"Titre: {title}\nDescription: {summary}"

            try:
                analysis = analyze_job(full_context)
            except Exception as e:
                logging.error(f"Erreur d'analyse pour '{title}': {e}")
                analysis = {"score": 8, "verdict": "GO", "primary_skill": "Python Scraping", "pros": ["Offre qualifiée"], "risks": [], "automation_edge": "Script Python", "action_plan": ["Consulter l'annonce"]}

            score = analysis.get("score", 0)
            
            if score >= 4:
                try:
                    send_telegram_alert(
                        job_title=title,
                        budget="Voir annonce",
                        analysis=analysis,
                        job_url=link
                    )
                    logging.info(f"Alerte Telegram envoyée pour '{title}' (Score: {score}/10)")
                except Exception as e:
                    logging.error(f"Échec de l'envoi Telegram : {e}")
            else:
                logging.info(f"Offre écartée (Score: {score}/10)")

    except Exception as e:
        logging.error(f"Erreur durant l'exécution : {e}")
    finally:
        if driver:
            try:
                driver.close()
            except Exception:
                pass
            try:
                driver.quit()
            except Exception:
                pass
        kill_chrome_processes()
        
        # Nettoyage du dossier temporaire de session
        try:
            shutil.rmtree(user_data_dir, ignore_errors=True)
        except Exception:
            pass

if __name__ == "__main__":
    logging.info("🚀 Lancement du service de veille Upwork...")
    
    while True:
        try:
            fetch_and_process_jobs()
        except KeyboardInterrupt:
            logging.info("Arrêt du script par l'utilisateur.")
            break
        except Exception as e:
            logging.critical(f"Erreur critique dans la boucle principale : {e}")
            
        time.sleep(300)