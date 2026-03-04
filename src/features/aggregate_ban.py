import pandas as pd

_ORDER = {c: i for i, c in enumerate("ABCDEFG", start=1)}

def dominant_label(s: pd.Series):
    vc = s.value_counts()
    if vc.empty:
        return None
    # if tie, take worse
    max_count = vc.max()
    tied = vc[vc == max_count].index.tolist()
    tied = sorted(tied, key=lambda x: _ORDER.get(x, 999), reverse=True)
    return tied[0]

def most_common_text(s: pd.Series):
    s2 = s.dropna().astype(str)
    if s2.empty:
        return None
    return s2.value_counts().index[0]

def aggregate_by_ban_id(joined: pd.DataFrame) -> pd.DataFrame:
    g = joined.groupby("identifiant_ban", dropna=False)
    out = g.agg(
        dpe_count=("etiquette_dpe", "size"),
        classe_dpe_dominante=("etiquette_dpe", dominant_label),
        conso_moy_mwh=("conso_totale_mwh", "mean"),
        conso_min_mwh=("conso_totale_mwh", "min"),
        conso_max_mwh=("conso_totale_mwh", "max"),
        nb_logements_moy=("nb_logements", "mean"),
        surface_moy=("surface_habitable_logement", "mean"),
        annee_construction_med=("annee_construction", "median"),
        type_batiment=("type_batiment", most_common_text),
        energie_chauffage=("type_energie_principale_chauffage", most_common_text),
        ban_label=("ban_label", most_common_text),
        ban_score=("ban_score", "max"),
        ban_lat=("ban_lat", "first"),
        ban_lon=("ban_lon", "first"),
    ).reset_index()

    out["pct_fg"] = g.apply(lambda x: float(x["etiquette_dpe"].isin(["F","G"]).mean())).values
    return out
