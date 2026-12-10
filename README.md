# Projet Python — Qualité de l'air dans les établissements (Sujet 5)

Programme d'analyse de données en Python permettant de lire, nettoyer, enrichir via une API publique et analyser la qualité de l'air (`PM10`, `PM2,5`, `NO2`) autour d'établissements scolaires et d'accueil en France métropolitaine.

## Équipe et répartition des rôles

- **Personne 1 — Aimadedine HOCINE** : Lecture et exploration du CSV (`traitement/lecture.py`)
- **Personne 2 — Anouar LECHHAB** : Nettoyage, validation et comptage des rejets (`traitement/lecture.py`)
- **Personne 3 — Toufik IDIREN** : Appels à l'API Open-Meteo et mise en cache (`traitement/enrichissement.py`)
- **Personne 4 — Yanis KEDDACHE** : Analyses statistiques et classements Pandas (`traitement/analyse.py`)
- **Personne 5 — Yanis BENAMRANE** : Calculs NumPy et indicateurs de dépassement (`traitement/analyse.py`)
- **Personne 6 — Alexandre FERON** : Exportation CSV/JSON, intégration dans `main.py` et documentation (`traitement/export.py`, `main.py`, `README.md`)
- 
## Fonctionnalités du programme

1. **Lecture et exploration (`traitement/lecture.py`)** : chargement de `5_etablissements.csv`, diagnostic des dimensions, types, valeurs manquantes et valeurs non numériques.
2. **Nettoyage et validation (`traitement/lecture.py`)** :
   - Normalisation des textes (espaces superflus supprimés, casse harmonisée).
   - Rejet et comptage séparé par motif : champs obligatoires vides (`champ_vide`), coordonnées non numériques (`coordonnees_illisibles`), coordonnées hors France métropolitaine (`hors_france` : latitude `[41, 52]`, longitude `[-5, 10]`), effectifs illisibles (`effectif_illisible`), effectifs négatifs ou nuls (`effectif_negatif_ou_nul`), dates invalides (`date_illisible`) et doublons (`doublon`).
3. **Enrichissement API (`traitement/enrichissement.py`)** : interrogation de l'API publique **Open-Meteo Air Quality** (`pm10`, `pm2_5`, `nitrogen_dioxide`) avec mise en cache par couple `(latitude, longitude)` afin de n'interroger chaque point géographique distinct qu'une seule fois.
4. **Analyse statistique (`traitement/analyse.py`)** :
   - Calcul avec **Pandas** (`groupby` + `agg`) des moyennes et maximums de `PM10`, `PM2,5` et `NO2` par établissement et par type d'établissement, avec classement décroissant et extraction du Top 5.
   - Calcul avec **NumPy** du nombre d'heures dépassant `15 µg/m³` de `PM2,5`, du maximum global atteint et du nombre total d'élèves concernés (après dédoublonnage des établissements).
5. **Exportation et synthèse (`traitement/export.py` et `main.py`)** : affichage du bilan complet dans la console et génération automatique de `rapport.csv` et `rapport.json`.

## Architecture du dépôt

```text
projet/
├── main.py                     # Point d'entrée principal du programme
├── 5_etablissements.csv        # Jeu de données brut fourni
├── requirements.txt            # Dépendances Python du projet
├── README.md                   # Documentation du projet
├── .gitignore                  # Fichiers et dossiers ignorés par Git
└── traitement/
    ├── __init__.py
    ├── lecture.py              # Exploration et nettoyage des données
    ├── enrichissement.py       # Appels à l'API Open-Meteo avec cache
    ├── analyse.py              # Agrégations Pandas et calculs NumPy
    └── export.py               # Génération de rapport.csv et rapport.json
