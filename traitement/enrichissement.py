import requests
import pandas as pd


URL_OPEN_METEO = "https://air-quality-api.open-meteo.com/v1/air-quality"


def recuperer_donnees_air(latitude: float, longitude: float, cache: dict) -> list[dict] | None:
    """
    Interroge l'API Open-Meteo Air Quality pour un couple (latitude, longitude).
    Utilise un dictionnaire `cache` pour n'interroger chaque point distinct qu'une seule fois.
    """
    
    coordonnees = (round(float(latitude), 4), round(float(longitude), 4))

    if coordonnees in cache:
        return cache[coordonnees]

    parametres = {
        "latitude": coordonnees[0],
        "longitude": coordonnees[1],
        "hourly": "pm10,pm2_5,nitrogen_dioxide",
    }

    try:
        reponse = requests.get(URL_OPEN_METEO, params=parametres, timeout=10)

        
        if reponse.status_code != 200:
            print(f"[Erreur HTTP {reponse.status_code}] Coordonnées {coordonnees}")
            cache[coordonnees] = None
            return None

        donnees_json = reponse.json()

       
        if not donnees_json or "hourly" not in donnees_json:
            print(f"[Réponse vide] Aucune donnée horaire pour {coordonnees}")
            cache[coordonnees] = None
            return None

        hourly = donnees_json["hourly"]
        heures = hourly.get("time", [])
        liste_pm10 = hourly.get("pm10", [])
        liste_pm2_5 = hourly.get("pm2_5", [])
        liste_no2 = hourly.get("nitrogen_dioxide", [])

        if not heures or not (liste_pm10 and liste_pm2_5 and liste_no2):
            print(f"[Données incomplètes] Polluants manquants pour {coordonnees}")
            cache[coordonnees] = None
            return None

        
        releves = []
        for t, pm10, pm2_5, no2 in zip(heures, liste_pm10, liste_pm2_5, liste_no2):
            # Ignorer les créneaux où toutes les mesures sont nulles
            if pm10 is None and pm2_5 is None and no2 is None:
                continue
            releves.append({
                "date_heure": t,
                "pm10": pm10,
                "pm2_5": pm2_5,
                "no2": no2,
            })

        if not releves:
            print(f"[Réponse vide] Toutes les valeurs sont nulles pour {coordonnees}")
            cache[coordonnees] = None
            return None

        
        cache[coordonnees] = releves
        return releves

    except requests.exceptions.Timeout:
        print(f"[Timeout] L'API n'a pas répondu à temps pour {coordonnees}")
    except requests.exceptions.RequestException as e:
        print(f"[Erreur réseau] Échec de la requête pour {coordonnees} : {e}")
    except ValueError:
        print(f"[Erreur JSON] Réponse illisible pour {coordonnees}")

    cache[coordonnees] = None
    return None


def enrichir_donnees(
    df_etablissements: pd.DataFrame,
    col_lat: str = "latitude",
    col_lon: str = "longitude",
) -> pd.DataFrame:
    """
    Enrichit le DataFrame des établissements avec les mesures PM10, PM2,5 et NO2.
    Retourne un DataFrame prêt pour l'analyse Pandas (Personne 4).
    """
    cache_api = {}
    lignes_enrichies = []

    for _, ligne in df_etablissements.iterrows():
        lat = ligne.get(col_lat)
        lon = ligne.get(col_lon)

        # Ignorer les lignes sans coordonnées valides
        if pd.isna(lat) or pd.isna(lon):
            continue

        releves = recuperer_donnees_air(lat, lon, cache_api)

        if releves:
            infos_etablissement = ligne.to_dict()
            for mesure in releves:
                ligne_complete = {**infos_etablissement, **mesure}
                lignes_enrichies.append(ligne_complete)

    print(f"Nombre de points géographiques distincts interrogés : {len(cache_api)}")

    if not lignes_enrichies:
        return pd.DataFrame()

    return pd.DataFrame(lignes_enrichies)



if __name__ == "__main__":
    # Exemple avec 3 établissements dont 2 partagent exactement les mêmes coordonnées
    df_test = pd.DataFrame([
        {"nom": "École Jean Jaurès", "type": "École", "latitude": 48.8566, "longitude": 2.3522},
        {"nom": "Crèche Les Lilas", "type": "Crèche", "latitude": 48.8566, "longitude": 2.3522},
        {"nom": "Collège Victor Hugo", "type": "Collège", "latitude": 49.0365, "longitude": 2.0761},
    ])

    df_resultat = enrichir_donnees(df_test)
    print("\nAperçu du DataFrame enrichi :")
    print(df_resultat.head())
    print("\nDimensions finales :", df_resultat.shape)