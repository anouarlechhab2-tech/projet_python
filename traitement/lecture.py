

import pandas as pd
import re
import sys


# Première fonction
def charger_csv(chemin, brut=False):
    """
    Charge le fichier CSV et retourne les données.
    """
    if brut:
        df = pd.read_csv(chemin, dtype=str, keep_default_na=False)
    else:
        df = pd.read_csv(chemin)
    return df


def normaliser_textes(df):
    """Nettoie les espaces et harmonise les textes du tableau."""
    resultat = df.copy()
    for colonne in resultat.select_dtypes(include=["object", "string"]).columns:
        resultat.loc[:, colonne] = resultat[colonne].map(
            lambda valeur: re.sub(r"\s+", " ", valeur).strip()
            if isinstance(valeur, str) else valeur
        )

    for colonne in ["etablissement", "ville"]:
        resultat.loc[:, colonne] = resultat[colonne].map(
            lambda valeur: valeur.title() if isinstance(valeur, str) else valeur
        )

    types_attendus = {
        "ecole primaire": "Ecole primaire",
        "college": "College",
        "lycee": "Lycee",
        "creche": "Creche",
        "centre de loisirs": "Centre de loisirs",
    }
    resultat.loc[:, "type"] = resultat["type"].map(
        lambda valeur: types_attendus.get(valeur.casefold(), valeur.capitalize())
        if isinstance(valeur, str) else valeur
    )
    resultat = resultat.replace(r"^\s*$", pd.NA, regex=True)
    return resultat


def nettoyer(df):
    """Nettoie les lignes et compte chaque rejet selon son premier défaut."""
    resultat = normaliser_textes(df)
    rejets = {}

    def rejeter(masque, motif):
        """Compte les lignes rejetées et les retire du tableau courant."""
        nonlocal resultat
        nombre = int(masque.sum())
        if nombre:
            rejets[motif] = nombre
            resultat = resultat.loc[~masque].copy()

    # Ordre des contrôles : vide, coordonnées, zone, effectif, date, doublon.
    # Un effectif vide est donc classé ici dans champ_vide, avant conversion.
    champs_obligatoires = [
        "etablissement", "type", "ville", "latitude", "longitude",
        "effectif", "date_releve",
    ]
    rejeter(resultat[champs_obligatoires].isna().any(axis=1), "champ_vide")

    for colonne in ["latitude", "longitude"]:
        texte = resultat[colonne].astype("string").str.replace(",", ".", regex=False)
        resultat[colonne] = pd.to_numeric(texte, errors="coerce")
    rejeter(resultat[["latitude", "longitude"]].isna().any(axis=1), "coordonnees_illisibles")

    hors_france = (
        ~resultat["latitude"].between(41, 52)
        | ~resultat["longitude"].between(-5, 10)
    )
    rejeter(hors_france, "hors_france")

    texte_effectif = resultat["effectif"].astype("string").str.replace(",", ".", regex=False)
    effectif_numerique = pd.to_numeric(texte_effectif, errors="coerce")
    rejeter(effectif_numerique.isna(), "effectif_illisible")
    rejeter(effectif_numerique <= 0, "effectif_negatif_ou_nul")
    resultat["effectif"] = effectif_numerique.loc[resultat.index].astype("int64")

    dates = pd.to_datetime(resultat["date_releve"], errors="coerce", format="mixed")
    rejeter(dates.isna(), "date_illisible")
    resultat["date_releve"] = dates.loc[resultat.index]

    # On ne déduplique qu'après les contrôles : les relevés d'une autre date restent valides.
    doublons = resultat.duplicated(
        subset=["etablissement", "ville", "date_releve"], keep="first"
    )
    rejeter(doublons, "doublon")
    return resultat.reset_index(drop=True), rejets


# Deuxième fonction

def explorer_donnees(df):

    informations = {}

    # 1. Forme du fichier
    informations["nombre_lignes"] = df.shape[0]
    informations["nombre_colonnes"] = df.shape[1]

    # 2. Noms des colonnes
    informations["colonnes"] = df.columns.tolist()

    # 3. Types des colonnes
    informations["types"] = df.dtypes.astype(str).to_dict()

    # 4. Valeurs manquantes
    informations["valeurs_manquantes"] = (
        df.isnull().sum().to_dict()
    )

    # 5. Vérification des colonnes numériques
    colonnes_numeriques = ["latitude", "longitude", "effectif"]

    valeurs_invalides = {}

    for colonne in colonnes_numeriques:

        conversion = pd.to_numeric(
            df[colonne], errors="coerce"
        )

        invalides = df[colonne].notna() & conversion.isna()

        valeurs_invalides[colonne] = (
            df.loc[invalides, colonne].tolist()
        )

    informations["valeurs_non_numeriques"] = valeurs_invalides

    return informations




if __name__ == "__main__":

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    df = charger_csv("5_etablissements.csv")

    resultat = explorer_donnees(df)

    print("===== EXPLORATION DES DONNEES =====")

    print("\nNombre de lignes :", resultat["nombre_lignes"])
    print("Nombre de colonnes :", resultat["nombre_colonnes"])

    print("\nColonnes :", resultat["colonnes"])

    print("\nTypes :", resultat["types"])

    print("\nValeurs manquantes :")
    print(resultat["valeurs_manquantes"])

    print("\nValeurs non numériques :")
    print(resultat["valeurs_non_numeriques"])

    df_brut = charger_csv("5_etablissements.csv", brut=True)
    df_propre, rejets = nettoyer(df_brut)
    total_rejets = sum(rejets.values())
    taux_rejet = total_rejets / len(df_brut) * 100 if len(df_brut) else 0

    print("\n===== BILAN DU NETTOYAGE =====")
    print("Lignes lues :", len(df_brut))
    print("Lignes retenues :", len(df_propre))
    print("Rejets par motif :", rejets)
    print("Total des rejets :", total_rejets)
    print("Taux de rejet :", f"{taux_rejet:.2f}%")
    print("\nTypes d'établissement :")
    print(df_propre["type"].value_counts())
    print("Nombre d'établissements distincts :", df_propre["etablissement"].nunique())
    points = df_propre[["latitude", "longitude"]].drop_duplicates().shape[0]
    print("Points géographiques distincts :", points)


