import os
import yaml
from src.etl.io import read_csv_any, save_parquet
from src.etl.enedis_ban_api import geocode_enedis_with_ban

cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
os.makedirs(cfg["paths"]["out_dir"], exist_ok=True)

cache_path = os.path.join(cfg["paths"]["out_dir"], "ban_cache_enedis.parquet")
enedis_ban, cache = geocode_enedis_with_ban(cfg, read_csv_any, cache_path=cache_path)

print("ENEDIS enrichi BAN:", enedis_ban.shape)
print("Taux ban_id non nul:", enedis_ban["ban_id"].notna().mean())
print(enedis_ban[["adresse_txt","ban_id","ban_score","ban_label"]].head(5))

save_parquet(enedis_ban, os.path.join(cfg["paths"]["out_dir"], "step2_enedis_ban.parquet"))
