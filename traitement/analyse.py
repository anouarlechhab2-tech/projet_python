import pandas as pd

POLLUANTS = ["pm10", "pm2_5", "no2"]


def _preparer_df_analyse(df: pd.DataFrame) -> pd.DataFrame:
    """Convertit les colonnes de polluants en numérique sans modifier l'original."""
    if df.empty:
        return df.copy()

    df_prep = df.copy()
    for col in POLLUANTS:
        if col in df_prep.columns:
            df_prep[col] = pd.to_numeric(df_prep[col], errors="coerce")
        else:
            df_prep[col] = pd.NA
    return df_prep


def stats_par_etablissement(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calcule la moyenne et le maximum de PM10, PM2,5 et NO2 par établissement,
    triés par ordre décroissant de PM2,5 moyen.
    """
    df_prep = _preparer_df_analyse(df)
    if df_prep.empty:
        return pd.DataFrame()

    cols_groupe = ["etablissement", "type"]
    if "ville" in df_prep.columns:
        cols_groupe.insert(1, "ville")

    stats = (
        df_prep.groupby(cols_groupe, dropna=False)[POLLUANTS]
        .agg(["mean", "max"])
    )

    stats.columns = [f"{polluant}_{stat}" for polluant, stat in stats.columns]
    stats = stats.reset_index()

    cols_numeriques = [f"{p}_{s}" for p in POLLUANTS for s in ("mean", "max")]
    stats[cols_numeriques] = stats[cols_numeriques].round(2)

    tri_cols = [c for c in ["pm2_5_mean", "pm10_mean", "no2_mean"] if c in stats.columns]
    if tri_cols:
        stats = stats.sort_values(by=tri_cols, ascending=False, na_position="last")

    return stats.reset_index(drop=True)


def stats_par_type(df: pd.DataFrame) -> pd.DataFrame:
    """
    Regroupe les établissements par type avec groupby() et agg(),
    calcule les moyennes et maximums des trois polluants, triés par ordre décroissant.
    """
    df_prep = _preparer_df_analyse(df)
    if df_prep.empty or "type" not in df_prep.columns:
        return pd.DataFrame()

    stats_type = (
        df_prep.groupby("type", dropna=False)[POLLUANTS]
        .agg(["mean", "max"])
    )

    stats_type.columns = [f"{polluant}_{stat}" for polluant, stat in stats_type.columns]
    stats_type = stats_type.reset_index()

    cols_numeriques = [f"{p}_{s}" for p in POLLUANTS for s in ("mean", "max")]
    stats_type[cols_numeriques] = stats_type[cols_numeriques].round(2)

    tri_cols = [c for c in ["pm2_5_mean", "pm10_mean", "no2_mean"] if c in stats_type.columns]
    if tri_cols:
        stats_type = stats_type.sort_values(by=tri_cols, ascending=False, na_position="last")

    return stats_type.reset_index(drop=True)


def ajouter_stats_aux_donnees(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute les colonnes de moyennes et maximums par établissement au DataFrame
    pour préparer l'export dans rapport.csv (Personne 6).
    """
    if df.empty:
        return df.copy()

    df_stats = stats_par_etablissement(df)
    cols_cle = ["etablissement", "type"]
    if "ville" in df.columns and "ville" in df_stats.columns:
        cols_cle.insert(1, "ville")

    return df.merge(df_stats, on=cols_cle, how="left")


def analyser_pandas(df: pd.DataFrame, top_n: int = 5) -> dict:
    """
    Exécute toutes les analyses Pandas (Personne 4) et retourne les DataFrames
    ainsi que les structures prêtes pour rapport.json et l'affichage dans main.py.
    """
    df_etab = stats_par_etablissement(df)
    df_type = stats_par_type(df)
    df_avec_calculs = ajouter_stats_aux_donnees(df)

    top_etab_json = df_etab.head(top_n).where(pd.notna(df_etab.head(top_n)), None).to_dict(orient="records")
    par_type_json = df_type.where(pd.notna(df_type), None).to_dict(orient="records")

    return {
        "df_enrichi_calculs": df_avec_calculs,
        "par_etablissement": df_etab,
        "top_etablissements": df_etab.head(top_n),
        "par_type": df_type,
        "resultats_json": {
            "top_5_etablissements": top_etab_json,
            "moyennes_par_type": par_type_json,
        },
    }


if __name__ == "__main__":
    donnees_exemple = pd.DataFrame([
        {"etablissement": "École Curie", "type": "Ecole primaire", "ville": "Paris", "pm10": 18.0, "pm2_5": 11.0, "no2": 25.0},
        {"etablissement": "École Curie", "type": "Ecole primaire", "ville": "Paris", "pm10": 26.0, "pm2_5": 19.0, "no2": 35.0},
        {"etablissement": "Lycée Voltaire", "type": "Lycee", "ville": "Lyon", "pm10": 30.0, "pm2_5": 22.0, "no2": 40.0},
        {"etablissement": "Collège Hugo", "type": "College", "ville": "Lyon", "pm10": 12.0, "pm2_5": 7.0, "no2": 15.0},
    ])

    resultats = analyser_pandas(donnees_exemple, top_n=5)

    print("===== TOP 5 ÉTABLISSEMENTS (PM2,5 MOYEN DÉCROISSANT) =====")
    print(resultats["top_etablissements"].to_string(index=False))

    print("\n===== MOYENNES ET MAX PAR TYPE D'ÉTABLISSEMENT =====")
    print(resultats["par_type"].to_string(index=False))
