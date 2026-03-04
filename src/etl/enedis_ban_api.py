import os
import time
import pandas as pd
import requests
from ..utils.cleaning import normalize_voie, clean_text

def geocode_enedis_with_ban(cfg, read_csv_any, cache_path: str):
    c = cfg["columns"]["enedis"]
    df = read_csv_any(cfg["paths"]["enedis_raw"], sep=",")

    keep = [c["annee"], c["numero_voie"], c["type_voie"], c["libelle_voie"], c["commune"],
            c["code_commune"], c["nb_logements"], c["conso_totale_mwh"]]
    missing = [col for col in keep if col not in df.columns]
    if missing:
        raise KeyError(f"Enedis: colonnes manquantes: {missing}")

    enedis = df[keep].copy()
    enedis.rename(columns={
        c["annee"]: "annee",
        c["numero_voie"]: "numero_voie",
        c["type_voie"]: "type_voie",
        c["libelle_voie"]: "libelle_voie",
        c["commune"]: "commune",
        c["code_commune"]: "code_commune",
        c["nb_logements"]: "nb_logements",
        c["conso_totale_mwh"]: "conso_totale_mwh",
    }, inplace=True)

    enedis["voie"] = enedis.apply(lambda r: normalize_voie(r["type_voie"], r["libelle_voie"]), axis=1)
    enedis["commune_norm"] = enedis["commune"].apply(clean_text)
    enedis["adresse_txt"] = enedis.apply(lambda r: f'{r["numero_voie"]} {r["voie"]}, {r["commune_norm"]}', axis=1)

    # load/create cache
    if os.path.exists(cache_path):
        cache = pd.read_parquet(cache_path)
    else:
        cache = pd.DataFrame(columns=["adresse_txt","ban_id","ban_label","ban_score","ban_citycode","ban_postcode","ban_lat","ban_lon"])

    search_url = cfg.get("ban_api", {}).get("search_url", "https://api-adresse.data.gouv.fr/search/")
    pause_every = int(cfg.get("ban_api", {}).get("pause_every", 50))
    pause_seconds = float(cfg.get("ban_api", {}).get("pause_seconds", 0.2))

    def geocode_one(address: str):
        r = requests.get(search_url, params={"q": address, "limit": 1}, timeout=20)
        r.raise_for_status()
        js = r.json()
        feats = js.get("features", [])
        if not feats:
            return None
        f = feats[0]
        props = f.get("properties", {})
        coords = (f.get("geometry", {}) or {}).get("coordinates", [None, None])
        lon, lat = coords[0], coords[1]
        return {
            "ban_id": props.get("id"),
            "ban_label": props.get("label"),
            "ban_score": props.get("score"),
            "ban_citycode": props.get("citycode"),
            "ban_postcode": props.get("postcode"),
            "ban_lon": lon,
            "ban_lat": lat,
        }

    # compute todo list (unique addresses not in cache)
    todo = pd.Series(enedis["adresse_txt"].unique())
    todo = todo[~todo.isin(cache["adresse_txt"])].tolist()

    new_rows = []
    for i, addr in enumerate(todo, start=1):
        try:
            res = geocode_one(addr)
            if res is None:
                new_rows.append({"adresse_txt": addr, "ban_id": None, "ban_label": None, "ban_score": None,
                                 "ban_citycode": None, "ban_postcode": None, "ban_lat": None, "ban_lon": None})
            else:
                new_rows.append({"adresse_txt": addr, **res})
        except Exception:
            new_rows.append({"adresse_txt": addr, "ban_id": None, "ban_label": None, "ban_score": None,
                             "ban_citycode": None, "ban_postcode": None, "ban_lat": None, "ban_lon": None})

        if pause_every > 0 and i % pause_every == 0:
            time.sleep(pause_seconds)

    if new_rows:
        cache = pd.concat([cache, pd.DataFrame(new_rows)], ignore_index=True)
        cache.drop_duplicates(subset=["adresse_txt"], inplace=True)
        cache.to_parquet(cache_path, index=False)

    # merge cache -> enedis enriched
    enedis_ban = enedis.merge(cache, how="left", on="adresse_txt")

    # numeric conversions
    enedis_ban["conso_totale_mwh"] = pd.to_numeric(enedis_ban["conso_totale_mwh"], errors="coerce")
    enedis_ban["nb_logements"] = pd.to_numeric(enedis_ban["nb_logements"], errors="coerce")
    enedis_ban["annee"] = pd.to_numeric(enedis_ban["annee"], errors="coerce")

    return enedis_ban, cache
