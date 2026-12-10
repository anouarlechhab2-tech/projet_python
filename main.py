import sys
from pathlib import Path

from traitement.analyse import analyser_pandas, analyser_pm25
from traitement.enrichissement import enrichir_donnees
from traitement.export import exporter_csv, exporter_json
from traitement.lecture import charger_csv, explorer_donnees, nettoyer

FICHIER_SOURCE = "5_etablissements.csv"
FICHIER_CSV_SORTIE = "rapport.csv"
FICHIER_JSON_SORTIE = "rapport.json"


def afficher_exploration(infos: dict) -> None:
    """Affiche le diagnostic initial du fichier CSV brut."""
    print("===== 1. EXPLORATION DU FICHIER =====")
    print(f"Fichier source      : {FICHIER_SOURCE}")
    print(f"Dimensions          : {infos['nombre_lignes']} lignes x {infos['nombre_colonnes']} colonnes")
    print(f"Colonnes            : {', '.join(infos['colonnes'])}")
    print("Valeurs manquantes  :", infos["valeurs_manquantes"])
    print("Non numériques      :", infos["valeurs_non_numeriques"])


def afficher_bilan_final(
    lignes_lues: int,
    lignes_retenues: int,
    rejets: dict,
    appels_api: int,
    res_pandas: dict,
    res_numpy: dict,
    chemin_csv: str,
    chemin_json: str,
) -> None:
    """Affiche le bilan complet du traitement dans la console."""
    total_rejets = sum(rejets.values())
    taux_rejet = (total_rejets / lignes_lues * 100) if lignes_lues else 0.0

    print("\n===== 2. BILAN DU NETTOYAGE ET DE L'API =====")
    print(f"Lignes lues           : {lignes_lues}")
    print(f"Lignes retenues       : {lignes_retenues}")
    print(f"Total lignes rejetées : {total_rejets} ({taux_rejet:.2f} %)")
    print("Détail des rejets par motif :")
    if rejets:
        for motif, nb in rejets.items():
            print(f"  - {motif} : {nb}")
    else:
        print("  - Aucun rejet")
    print(f"Appels API distincts  : {appels_api}")

    print("\n===== 3. CLASSEMENT PAR TYPE D'ÉTABLISSEMENT (MOYENNES DÉCROISSANTES) =====")
    df_type = res_pandas.get("par_type")
    if df_type is not None and not df_type.empty:
        print(df_type.to_string(index=False))
    else:
        print("Aucune donnée disponible par type d'établissement.")

    print("\n===== 4. TOP 5 ÉTABLISSEMENTS (PM2,5 MOYEN DÉCROISSANT) =====")
    df_top = res_pandas.get("top_etablissements")
    if df_top is not None and not df_top.empty:
        print(df_top.to_string(index=False))
    else:
        print("Aucune donnée disponible pour le classement des établissements.")

    print("\n===== 5. INDICATEURS NUMPY (PM2,5 > 15 µg/m³) =====")
    print(f"Heures de dépassement (PM2,5 > 15 µg/m³)    : {res_numpy['heures_depassement']}")
    print(f"Maximum PM2,5 atteint (tous établissements) : {res_numpy['maximum_pm2_5']} µg/m³")
    print(f"Établissements concernés (>= 1 dépassement) : {len(res_numpy['etablissements_concernes'])}")
    print(f"Élèves concernés (effectif dédoublonné)     : {res_numpy['eleves_concernes']}")

    print("\n===== 6. FICHIERS GÉNÉRÉS =====")
    print(f"Export CSV  : {chemin_csv}")
    print(f"Export JSON : {chemin_json}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    # Étape 1 : Lecture et exploration
    df_lecture = charger_csv(FICHIER_SOURCE, brut=False)
    infos_exploration = explorer_donnees(df_lecture)
    afficher_exploration(infos_exploration)

    # Étape 2 : Nettoyage et comptage des rejets
    df_brut = charger_csv(FICHIER_SOURCE, brut=True)
    lignes_lues = len(df_brut)
    df_propre, rejets = nettoyer(df_brut)
    lignes_retenues = len(df_propre)

    # Nombre de points géographiques distincts interrogés (arrondis à 4 décimales comme dans enrichissement.py)
    appels_api = int(
        df_propre.apply(
            lambda r: (round(float(r["latitude"]), 4), round(float(r["longitude"]), 4)),
            axis=1,
        ).nunique()
    ) if not df_propre.empty else 0

    # Étape 3 : Enrichissement via l'API Open-Meteo
    print("\nInterrogation de l'API Open-Meteo Air Quality en cours...")
    df_enrichi = enrichir_donnees(df_propre)

    if df_enrichi.empty:
        print("Attention : aucune donnée qualité de l'air n'a pu être récupérée.")
        df_enrichi = df_propre.copy()

    # Étape 4 : Analyse Pandas & NumPy
    res_pandas = analyser_pandas(df_enrichi, top_n=5)
    res_numpy = analyser_pm25(df_enrichi)

    # Étape 5 : Exportation des rapports CSV et JSON
    df_pour_csv = res_pandas["df_enrichi_calculs"]
    resultats_json = {
        **res_pandas["resultats_json"],
        "indicateurs_pm2_5_numpy": res_numpy,
    }

    chemin_csv = exporter_csv(df_pour_csv, FICHIER_CSV_SORTIE)
    chemin_json = exporter_json(
        source=Path(FICHIER_SOURCE).name,
        lignes_lues=lignes_lues,
        lignes_retenues=lignes_retenues,
        rejets=rejets,
        appels_api=appels_api,
        resultats=resultats_json,
        chemin_fichier=FICHIER_JSON_SORTIE,
    )

    # Affichage du bilan final dans la console
    afficher_bilan_final(
        lignes_lues=lignes_lues,
        lignes_retenues=lignes_retenues,
        rejets=rejets,
        appels_api=appels_api,
        res_pandas=res_pandas,
        res_numpy=res_numpy,
        chemin_csv=chemin_csv,
        chemin_json=chemin_json,
    )


if __name__ == "__main__":
    main()