import os
import yaml
import pandas as pd
from src.features.quality_ban import build_quality_report, save_report

cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
out_dir = cfg["paths"]["out_dir"]

dpe = pd.read_parquet(os.path.join(out_dir, "step1_dpe_ban.parquet"))
enedis = pd.read_parquet(os.path.join(out_dir, "step2_enedis_ban.parquet"))
joined = pd.read_parquet(os.path.join(out_dir, "step3_joined_ban.parquet"))

report = build_quality_report(dpe, enedis, joined)
print(report)

save_report(report, os.path.join(out_dir, "quality_report_ban.json"))
