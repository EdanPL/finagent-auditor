# FinAgent-Auditor

Pipeline d'audit financier automatisé combinant extraction documentaire (PDF), structuration stricte via LLM (Gemini + Pydantic) et contrôles comptables déterministes.

## Contexte et Architecture

Dans un environnement bancaire et financier, l'automatisation du traitement des factures exige une séparation stricte entre l'extraction intelligente et la vérification arithmétique afin d'éliminer tout risque d'hallucination numérique :

1. **Ingestion documentaire (`src/finagent/extractor.py`)** : Extraction du texte brut des factures PDF page par page via `pdfplumber`.
2. **Structuration IA (`src/finagent/agent.py`)** : Conversion du texte non structuré en schéma Python strictement typé (`Pydantic`) via l'API Google GenAI (`gemini-3.5-flash-lite`) avec verrouillage sur la fidélité aux montants bruts inscrits sur le document.
3. **Moteur d'audit hybride (`src/finagent/auditor.py`)** :
   - **Contrôles déterministes en Python** : vérification du calcul de TVA ($HT \times taux$), vérification du total ($HT + TVA = TTC$ avec tolérance d'arrondi de `0.02 EUR`) et détection de doublons inter-factures.
   - **Synthèse de conformité par IA** : génération d'une note d'audit et d'une recommandation opérationnelle uniquement lorsqu'une anomalie est confirmée.
4. **Orchestration et Reporting (`src/finagent/main.py`)** : Interface CLI exportant un rapport d'audit consolidable aux formats Excel (`.xlsx`) et CSV.

## Structure du Projet

```text
finagent-auditor/
├── data/
│   ├── input_pdfs/          # Jeu de factures PDF à auditer
│   └── output/              # Rapports d'audit générés (.xlsx / .csv)
├── scripts/
│   └── generate_invoices.py # Générateur de factures synthétiques (conformes et piégées)
├── src/finagent/
│   ├── extractor.py         # Extraction PDF
│   ├── agent.py             # Agent LLM + Structured Outputs (Pydantic)
│   ├── auditor.py           # Règles métier déterministes + Agent de conformité
│   └── main.py              # Point d'entrée CLI et export
└── tests/
    └── test_auditor.py      # Tests unitaires déterministes (pytest)
```

## Installation et Exécution

```bash
# 1. Créer et activer l'environnement virtuel
python -m venv .venv
.\.venv\Scripts\activate

# 2. Installer les dépendances
pip install google-genai pydantic pdfplumber pandas openpyxl python-dotenv pytest fpdf2

# 3. Configurer la clé API Gemini
# Créer un fichier .env à la racine et ajouter :
# GEMINI_API_KEY=votre_cle_api_ici

# 4. Générer le jeu de données de test (8 factures dont 3 anomalies)
python scripts/generate_invoices.py

# 5. Lancer les tests unitaires
$env:PYTHONPATH="src"; pytest -v

# 6. Exécuter l'audit complet et générer les rapports Excel/CSV
$env:PYTHONPATH="src"; python -m finagent.main
```