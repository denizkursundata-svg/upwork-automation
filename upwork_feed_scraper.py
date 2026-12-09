import logging
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.common.exceptions import WebDriverException

from job_analyzer import analyze_job
from Telegram_notifier import send_telegram_alert

BASE_URL = "https://www.upwork.com"
SEARCH_URL = f"{BASE_URL}/nx/search/jobs/?q=python%20scraping&sort=recency"
SEEN_DB = Path(__file__).with_name("seen_jobs.sqlite3")
CHECK_INTERVAL_SECONDS = 300

KEYWORDS_WHITELIST = [
    "scrape", "scraping", "playwright", "beautifulsoup", "selenium",
    "pandas", "csv", "excel", "cleaning", "etl", "script", "automation", "api",
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(Path(__file__).with_name("scraper.log"), encoding="utf-8"),
        logging.StreamHandler(),
    ],
)


def contains_target_keywords(text: str) -> bool:
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in KEYWORDS_WHITELIST)


def initialize_seen_store() -> None:
    with closing(sqlite3.connect(SEEN_DB)) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS seen_jobs (job_id TEXT PRIMARY KEY, first_seen TEXT DEFAULT CURRENT_TIMESTAMP)"
        )
        connection.commit()


def mark_job_seen(job_id: str) -> bool:
    """Return True only for a job ID not already stored."""
    with closing(sqlite3.connect(SEEN_DB)) as connection:
        cursor = connection.execute(
            "INSERT OR IGNORE INTO seen_jobs (job_id) VALUES (?)", (job_id,)
        )
        connection.commit()
        return cursor.rowcount == 1


def extract_job_id(link: str) -> str:
    return link.rstrip("/").split("/")[-1]


def fetch_and_process_jobs() -> None:
    logging.info("Vérification des nouvelles offres Upwork...")
    options = webdriver.ChromeOptions()
    options.add_argument("--headless=new")
    options.add_argument("--window-size=1440,1200")

    driver = None
    try:
        # Selenium Manager locates/installs the compatible driver. No global
        # Chrome process is killed and no personal browser profile is reused.
        driver = webdriver.Chrome(options=options)
        driver.get(SEARCH_URL)
        time.sleep(6)

        page_text = driver.page_source
        if "Verify you are human" in page_text or "Just a moment..." in driver.title:
            logging.warning(
                "Page de vérification détectée. Arrêt sans tentative de contournement."
            )
            return

        soup = BeautifulSoup(page_text, "html.parser")
        job_cards = (
            soup.select("[data-test='JobTile']")
            or soup.find_all("article")
            or soup.select("section.up-card-section")
            or soup.select("[data-test='job-tile-list'] > div")
        )

        if not job_cards:
            logging.info("Aucune carte d'offre détectée. La structure de la page a peut-être changé.")
            return

        logging.info("%s cartes d'offres détectées.", len(job_cards))
        for card in job_cards:
            title_elem = (
                card.select_one("[data-test='job-tile-title-link']")
                or card.find("h2")
                or card.find("h3")
                or card.select_one("a.up-n-link")
            )
            if not title_elem:
                continue

            link_elem = title_elem if title_elem.name == "a" else title_elem.find_parent("a", href=True)
            if not link_elem or not link_elem.get("href"):
                link_elem = card.find("a", href=True)
            if not link_elem:
                continue

            link = urljoin(BASE_URL, link_elem["href"])
            if "/jobs/" not in link and "/nx/search/jobs/details/" not in link:
                continue

            title = title_elem.get_text(" ", strip=True)
            summary_elem = (
                card.select_one("[data-test='JobDescription']")
                or card.select_one("[data-test='job-description']")
                or card.find("p")
                or card
            )
            summary = summary_elem.get_text(" ", strip=True)
            job_id = extract_job_id(link)

            if not job_id or not mark_job_seen(job_id):
                continue
            if not contains_target_keywords(f"{title} {summary}"):
                continue

            logging.info("Offre candidate détectée : %s", title)
            analysis = analyze_job(f"Titre : {title}\nDescription : {summary}")

            # Only a valid GO analysis above the configured threshold is sent.
            # REVIEW/NO-GO and AI failures are deliberately not auto-qualified.
            if analysis["verdict"] == "GO" and analysis["score"] >= 4:
                try:
                    send_telegram_alert(
                        job_title=title,
                        budget="Voir annonce",
                        analysis=analysis,
                        job_url=link,
                    )
                    logging.info("Alerte envoyée pour '%s' (%s/10).", title, analysis["score"])
                except Exception:
                    logging.exception("Échec de l'envoi Telegram pour '%s'.", title)
            else:
                logging.info(
                    "Offre non transmise automatiquement : verdict=%s, score=%s.",
                    analysis["verdict"],
                    analysis["score"],
                )

    except WebDriverException:
        logging.exception(
            "Impossible de lancer ou piloter Chrome. Vérifier Chrome, Selenium et l'accès autorisé au site."
        )
    except Exception:
        logging.exception("Erreur durant l'exécution du scraper.")
    finally:
        if driver is not None:
            try:
                driver.quit()
            except Exception:
                logging.exception("Erreur lors de la fermeture du navigateur.")


def main() -> None:
    initialize_seen_store()
    logging.info("Démarrage de la veille. Arrêt avec Ctrl+C.")
    while True:
        try:
            fetch_and_process_jobs()
        except KeyboardInterrupt:
            logging.info("Arrêt demandé par l'utilisateur.")
            break
        except Exception:
            logging.exception("Erreur dans la boucle principale.")
        time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()
