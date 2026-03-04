import os
import yaml
from src.etl.io import read_csv_any, save_parquet
from src.etl.dpe_ban import load_and_prepare_dpe_ban

cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
os.makedirs(cfg["paths"]["out_dir"], exist_ok=True)

dpe = load_and_prepare_dpe_ban(cfg, read_csv_any)

print("DPE gardés (BAN ok):", dpe.shape)
print(dpe.head(5))

save_parquet(dpe, os.path.join(cfg["paths"]["out_dir"], "step1_dpe_ban.parquet"))
