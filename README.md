# 🤖 Autonomous Upwork Job Scout & AI Lead Scorer

Un pipeline automatisé 24/7 en Python conçu pour scruter les annonces Upwork en temps réel, évaluer leur pertinence sémantique via un modèle d'IA local (Llama 3.2 3B / Ollama) et envoyer des alertes qualifiées sur Telegram.

## 📌 Contexte & Objectif
Sur les plateformes de freelancing comme Upwork, la réactivité lors de la publication d'une offre est déterminante. Ce projet automatise la veille et le tri des offres pour cibler uniquement les opportunités adaptées à un profil junior (scraping public, automatisation Python, nettoyage de données).

## 🏗 Architecture & Flux de données

1. **Scraping & Bypass anti-bot (`upwork_feed_scraper.py`)** :
   - Navigation automatisée via `undetected-chromedriver` et parsing HTML avec `BeautifulSoup4`.
   - Utilisation de profils temporaires isolés (`tempfile`) pour garantir l'exécution stable en arrière-plan sans verrous de profil.
   - Pré-filtrage par mots-clés (`scraping`, `pandas`, `automation`, `csv`).

2. **Évaluation Sémantique par IA (`job_analyzer.py`)** :
   - Analyse du contenu par le modèle local `llama3.2:3b` hébergé via **Ollama**.
   - Sortie contrainte au format JSON strict (`format: "json"`).
   - Scoring sur 10 basé sur le niveau de difficulté et le potentiel d'automatisation.

3. **Notification Temps Réel (`Telegram_notifier.py`)** :
   - Envoi instantané des offres qualifiées ($\ge 4/10$) sur Telegram via Bot API.

## 🛠 Tech Stack

- **Langage** : Python 3.12+
- **Scraping & Parsing** : `undetected-chromedriver`, `beautifulsoup4`
- **IA Locale** : Ollama (`llama3.2:3b`)
- **API & Delivery** : Requests, Telegram Bot API
- **Configuration** : `python-dotenv`

## 🚀 Installation & Utilisation

1. **Cloner le projet** :
   ```bash
   git clone [https://github.com/votre-compte/upwork-automation.git](https://github.com/votre-compte/upwork-automation.git)
   cd upwork-automation