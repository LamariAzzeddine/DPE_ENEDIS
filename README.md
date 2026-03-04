# Projet DPE × Enedis — Fusion via BAN (identifiant BAN)

Objectif : fusionner les diagnostics DPE et les consommations Enedis **via l'identifiant BAN**.
- Côté DPE : `identifiant_ban` est déjà présent (géocodage BAN).
- Côté Enedis : on géocode l'adresse via l'API BAN pour obtenir `ban_id`.

## Données à placer
- `data/raw/dpe_80.csv`
- `data/raw/enedis_80.csv`

## Installation
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
```

## Exécution étape par étape
1) DPE -> `step1_dpe_ban.py`
```bash
python step1_dpe_ban.py
```

2) Enedis -> géocodage BAN + cache -> `step2_enedis_ban_api.py`
```bash
python step2_enedis_ban_api.py
```

3) Jointure sur identifiant BAN -> `step3_join_ban.py`
```bash
python step3_join_ban.py
```

4) Agrégation par adresse BAN -> `step4_aggregate_ban.py`
```bash
python step4_aggregate_ban.py
```

## Sorties attendues (dans `data/processed/`)
- `step1_dpe_ban.parquet`
- `ban_cache_enedis.parquet`
- `step2_enedis_ban.parquet`
- `step3_joined_ban.parquet`
- `step4_by_ban_id.parquet`
- `quality_report_ban.json`

## Notes
- L'API `api-adresse.data.gouv.fr` est indiquée comme dépréciée ; si elle ne répond plus, modifie `config.yaml > ban_api.search_url`.
- Le cache évite de re-géocoder les mêmes adresses à chaque relance.
