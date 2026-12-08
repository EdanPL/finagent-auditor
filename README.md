# FinAgent-Auditor

Pipeline d'audit financier automatisé combinant extraction documentaire (PDF), structuration stricte via LLM (Gemini + Pydantic) et contrôles de cohérence comptable.

## Architecture

- `src/finagent/extractor.py` : Extraction du texte brut des factures PDF.
- `src/finagent/agent.py` : Structuration des données financières via LLM et validation de schéma Pydantic.
- `src/finagent/auditor.py` : Vérifications mathématiques (HT, TVA, TTC) et détection d'anomalies ou de doublons.
- `scripts/generate_invoices.py` : Générateur de jeu de données synthétiques (factures valides et cas d'erreurs).

## Installation

1. Cloner le dépôt et installer les dépendances (`poetry install` ou `pip install -r requirements.txt`).
2. Copier `.env.example` vers `.env` et renseigner `GEMINI_API_KEY`.
3. Générer le jeu de test : `python scripts/generate_invoices.py`.