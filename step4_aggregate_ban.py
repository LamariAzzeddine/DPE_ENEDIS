import os
import yaml
import pandas as pd
from src.features.aggregate_ban import aggregate_by_ban_id

cfg = yaml.safe_load(open("config.yaml", "r", encoding="utf-8"))
out_dir = cfg["paths"]["out_dir"]

joined = pd.read_parquet(os.path.join(out_dir, "step3_joined_ban.parquet"))
by_ban = aggregate_by_ban_id(joined)

print("BY_BAN:", by_ban.shape)
print(by_ban.head(5))

by_ban.to_parquet(os.path.join(out_dir, "step4_by_ban_id.parquet"), index=False)
