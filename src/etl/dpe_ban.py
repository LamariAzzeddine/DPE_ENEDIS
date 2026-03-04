import pandas as pd

def load_and_prepare_dpe_ban(cfg, read_csv_any):
    c = cfg["columns"]["dpe"]
    df = read_csv_any(cfg["paths"]["dpe_raw"], sep=",")

    # Colonnes réellement téléchargées (DPE 80)
    keep = [
        c["etiquette_dpe"],
        c["identifiant_ban"],
        c["score_ban"],
        c["statut_geocodage"],
        c["x_ban"],
        c["y_ban"],
        c["surface_habitable_logement"],
        c["annee_construction"],
        c["type_batiment"],
        c["type_energie_principale_chauffage"],
    ]

    missing = [col for col in keep if col not in df.columns]
    if missing:
        raise KeyError(f"Colonnes DPE manquantes : {missing}")

    out = df[keep].copy()

    # Renommage standard
    out.rename(columns={
        c["etiquette_dpe"]: "etiquette_dpe",
        c["identifiant_ban"]: "identifiant_ban",
        c["score_ban"]: "score_ban",
        c["statut_geocodage"]: "statut_geocodage",
        c["x_ban"]: "x_ban",
        c["y_ban"]: "y_ban",
        c["surface_habitable_logement"]: "surface_habitable_logement",
        c["annee_construction"]: "annee_construction",
        c["type_batiment"]: "type_batiment",
        c["type_energie_principale_chauffage"]: "type_energie_principale_chauffage",
    }, inplace=True)

    # Nettoyage DPE
    out["etiquette_dpe"] = out["etiquette_dpe"].astype(str).str.strip().str.upper()
    out = out[out["etiquette_dpe"].isin(list("ABCDEFG"))].copy()

    # Conversions numériques
    out["score_ban"] = pd.to_numeric(out["score_ban"], errors="coerce")
    out["surface_habitable_logement"] = pd.to_numeric(out["surface_habitable_logement"], errors="coerce")
    out["annee_construction"] = pd.to_numeric(out["annee_construction"], errors="coerce")

    # Filtrage qualité BAN
    min_score = float(cfg.get("ban_api", {}).get("min_score", 0.5))
    out = out[
        (out["identifiant_ban"].notna()) &
        (out["score_ban"].fillna(0) >= min_score)
    ].copy()

    return out
