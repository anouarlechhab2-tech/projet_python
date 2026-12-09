import csv
import json
from pathlib import Path


def _nettoyer_valeur_json(valeur):
    """Convertit les types pandas/NumPy (int64, float64, NaN, etc.) en types natifs Python."""
    if hasattr(valeur, "item"):
        valeur = valeur.item()
    if isinstance(valeur, float) and (valeur != valeur):  # gestion NaN
        return None
    if isinstance(valeur, dict):
        return {str(k): _nettoyer_valeur_json(v) for k, v in valeur.items()}
    if isinstance(valeur, (list, tuple)):
        return [_nettoyer_valeur_json(v) for v in valeur]
    return valeur


def exporter_csv(donnees, chemin_fichier="rapport.csv"):
    """
    Écrit les enregistrements valides dans rapport.csv en utilisant csv.DictWriter.
    Accepte soit une liste de dictionnaires, soit un DataFrame pandas.
    """
    if hasattr(donnees, "to_dict"):
        lignes = donnees.to_dict(orient="records")
        colonnes = list(donnees.columns)
    else:
        lignes = list(donnees)
        colonnes = list(lignes[0].keys()) if lignes else []

    chemin = Path(chemin_fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with open(chemin, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=colonnes)
        writer.writeheader()
        writer.writerows(lignes)

    return str(chemin)


def exporter_json(
    source,
    lignes_lues,
    lignes_retenues,
    rejets,
    appels_api,
    resultats,
    chemin_fichier="rapport.json",
):
    """
    Écrit le bilan agrégé, le détail des rejets par motif et les résultats
    dans rapport.json en respectant la structure imposée.
    """
    bilan = {
        "source": source,
        "lignes_lues": int(lignes_lues),
        "lignes_retenues": int(lignes_retenues),
        "rejets": _nettoyer_valeur_json(rejets),
        "appels_api": int(appels_api),
        "resultats": _nettoyer_valeur_json(resultats),
    }

    chemin = Path(chemin_fichier)
    chemin.parent.mkdir(parents=True, exist_ok=True)

    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(bilan, f, indent=2, ensure_ascii=False)

    return str(chemin)


if __name__ == "__main__":
    # Jeu de test autonome pour vérifier export.py sans les autres modules
    donnees_test = [
        {
            "etablissement": "Ecole primaire Girard",
            "type": "Ecole primaire",
            "ville": "Tours",
            "latitude": 47.4021,
            "longitude": 0.6712,
            "effectif": 312,
            "date_releve": "2026-02-09",
            "pm10_moy": 18.4,
            "pm10_max": 32.1,
            "pm2_5_moy": 11.2,
            "pm2_5_max": 19.5,
            "no2_moy": 21.0,
            "no2_max": 38.4,
        },
        {
            "etablissement": "Collège Jean Moulin",
            "type": "Collège",
            "ville": "Lyon",
            "latitude": 45.7640,
            "longitude": 4.8357,
            "effectif": 540,
            "date_releve": "2026-02-09",
            "pm10_moy": 22.1,
            "pm10_max": 41.0,
            "pm2_5_moy": 14.8,
            "pm2_5_max": 24.3,
            "no2_moy": 29.5,
            "no2_max": 51.2,
        },
    ]

    rejets_test = {
        "champ_vide": 4,
        "coordonnees_illisibles": 2,
        "hors_france_metropolitaine": 3,
        "effectif_invalide": 5,
        "doublon": 6,
    }

    resultats_test = {
        "moyennes_par_type_etablissement": [
            {"type": "Collège", "pm10_moy": 22.1, "pm2_5_moy": 14.8, "no2_moy": 29.5},
            {"type": "Ecole primaire", "pm10_moy": 18.4, "pm2_5_moy": 11.2, "no2_moy": 21.0},
        ],
        "heures_depassement_pm2_5_15": 142,
        "pm2_5_max_global": 24.3,
        "eleves_etablissements_depassement": 852,
    }

    csv_path = exporter_csv(donnees_test, "rapport.csv")
    json_path = exporter_json(
        source="5_etablissements.csv",
        lignes_lues=301,
        lignes_retenues=281,
        rejets=rejets_test,
        appels_api=48,
        resultats=resultats_test,
        chemin_fichier="rapport.json",
    )
    print(f"Test OK -> {csv_path} et {json_path} générés.")