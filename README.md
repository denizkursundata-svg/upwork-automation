# Upwork Job Scout — projet personnel en développement

Projet personnel Python qui explore un flux de veille d'offres, applique un préfiltrage par mots-clés, demande une analyse à un modèle local via Ollama et peut transmettre les résultats qualifiés à Telegram.

**Statut : prototype expérimental.** Le fonctionnement dépend de l'évolution du site Upwork, de l'accès réseau, de Chrome, de Selenium et du modèle Ollama local. Aucune disponibilité 24/7 ni collecte en temps réel n'est garantie.

## Flux général

1. **Collecte** — Selenium ouvre une page de recherche Upwork et BeautifulSoup analyse les cartes d'offres rendues.
2. **Préfiltrage** — une liste de mots-clés réduit les annonces à analyser.
3. **Déduplication** — les identifiants déjà vus sont conservés dans une base SQLite locale `seen_jobs.sqlite3`.
4. **Analyse** — `job_analyzer.py` envoie le texte à Ollama via son endpoint `/api/chat`.
5. **Notification** — seules les analyses avec verdict `GO` et score suffisant peuvent être envoyées à Telegram.

En cas d'indisponibilité ou de réponse invalide d'Ollama, l'analyse est classée `REVIEW` avec un score nul : aucune qualification automatique positive n'est faite.

## Technologies

- Python 3.10+
- Selenium 4 et Chrome
- BeautifulSoup
- Ollama avec le modèle `llama3.2:3b`
- SQLite
- Requests et python-dotenv
- Telegram Bot API

## Prérequis

- Python installé
- Google Chrome installé
- Ollama installé et démarré localement
- Modèle téléchargé : `ollama pull llama3.2:3b`
- Un bot Telegram et un identifiant de conversation, si les notifications sont souhaitées
- Accès à Upwork et utilisation conforme à ses conditions

## Installation

```bash
git clone https://github.com/denizkursundata-svg/upwork-automation.git
cd upwork-automation
python -m venv .venv
```

Windows : `.venv\Scripts\Activate.ps1`

macOS / Linux : `source .venv/bin/activate`

```bash
python -m pip install -r requirements.txt
```

Selenium Manager tente de détecter le navigateur et de gérer le pilote compatible au premier lancement. Une connexion Internet peut être nécessaire.

## Configuration Telegram

Créer un fichier local `.env` à la racine :

```dotenv
TELEGRAM_BOT_TOKEN=remplacer_par_le_token_du_bot
TELEGRAM_CHAT_ID=remplacer_par_l_identifiant_de_conversation
```

Ne jamais publier le fichier `.env` ni un véritable token. Les variables sont facultatives si les notifications ne sont pas utilisées, mais l'envoi Telegram échouera sans elles.

## Configuration Ollama

```bash
ollama pull llama3.2:3b
```

L'analyseur utilise par défaut `http://127.0.0.1:11434/api/chat`.

## Lancement

```bash
python upwork_feed_scraper.py
```

Le contrôle se répète toutes les cinq minutes. Arrêter avec `Ctrl+C`.

## Tests

```bash
python -m unittest discover -s tests -v
```

Les tests couvrent la validation du format d'analyse et le comportement de repli sans solliciter Ollama.

## Limites et précautions

- Le HTML et les sélecteurs Upwork peuvent changer à tout moment.
- L'automatisation peut être bloquée ou interdite selon les conditions de la plateforme. Vérifier les conditions d'utilisation et ne pas contourner les protections, contrôles d'accès ou CAPTCHA. Le programme s'arrête s'il détecte une page de vérification.
- Le mode headless peut ne pas fonctionner selon le contexte de connexion.
- Les évaluations IA peuvent être erronées : vérifier chaque annonce manuellement avant de candidater.
- Les annonces marquées `REVIEW` ou `NO-GO` ne sont pas envoyées comme opportunités validées.
- La base locale de déduplication et les logs sont des fichiers générés, ignorés par Git.

## Structure

```text
upwork-automation/
├── upwork_feed_scraper.py
├── job_analyzer.py
├── Telegram_notifier.py
├── requirements.txt
├── .gitignore
├── tests/
└── README.md
```

## État du projet

Prototype personnel incomplet, conservé comme terrain d'apprentissage Python, automatisation, API, scraping autorisé et intégration d'un modèle local. Il ne constitue pas encore un produit prêt pour une utilisation professionnelle.
