import os
import yaml
import pandas as pd

cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
out_dir = cfg["paths"]["out_dir"]

dpe = pd.read_parquet(os.path.join(out_dir, "step1_dpe_ban.parquet"))
enedis = pd.read_parquet(os.path.join(out_dir, "step2_enedis_ban.parquet"))

joined = dpe.merge(
    enedis,
    how="right",
    left_on="identifiant_ban",
    right_on="ban_id",
    suffixes=("_dpe", "_enedis")
)

print("JOINED:", joined.shape)
print("Taux match conso:", joined["conso_totale_mwh"].notna().mean())

joined.to_parquet(os.path.join(out_dir, "step3_joined_ban.parquet"), index=False)
