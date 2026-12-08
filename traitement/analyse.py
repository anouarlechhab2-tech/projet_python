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
