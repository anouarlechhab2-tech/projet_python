

import pandas as pd
import re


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


