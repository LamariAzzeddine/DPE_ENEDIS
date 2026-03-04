import json
import pandas as pd

def build_quality_report(dpe: pd.DataFrame, enedis: pd.DataFrame, joined: pd.DataFrame) -> dict:
    report = {}
    report["rows"] = {
        "dpe": int(dpe.shape[0]),
        "enedis": int(enedis.shape[0]),
        "joined": int(joined.shape[0]),
    }
    report["unique"] = {
        "dpe_ban_ids": int(dpe["identifiant_ban"].nunique()),
        "enedis_ban_ids": int(enedis["ban_id"].nunique()),
    }
    report["match_rate_conso_on_dpe_rows"] = float(joined["conso_totale_mwh"].notna().mean())
    report["dpe_distribution"] = dpe["etiquette_dpe"].value_counts(dropna=False).to_dict()
    report["ban_id_rate_enedis_rows"] = float(enedis["ban_id"].notna().mean())
    report["ban_score_stats_enedis"] = {
        "mean": float(pd.to_numeric(enedis["ban_score"], errors="coerce").mean()),
        "median": float(pd.to_numeric(enedis["ban_score"], errors="coerce").median()),
    }
    return report

def save_report(report: dict, path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
