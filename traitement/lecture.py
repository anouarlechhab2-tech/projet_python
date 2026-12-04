

import pandas as pd


# Première fonction
def charger_csv(chemin):
    """
    Charge le fichier CSV et retourne les données.
    """
    df = pd.read_csv(chemin)
    return df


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


