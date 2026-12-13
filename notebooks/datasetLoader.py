from pathlib import Path
import pandas as pd
from datasets import load_dataset

# 1. Download / load from Hugging Face Hub (cached locally by `datasets`)
ds = load_dataset("Tobi-Bueck/customer-support-tickets")
print("Splits:", ds)

# 2. Convert splits to a single DataFrame for inspection
# (Check `ds.keys()` first; typically there is at least "train", sometimes "test")
df = pd.concat(
    [split.to_pandas().assign(split=name) for name, split in ds.items()],
    ignore_index=True,
)

print("Shape:", df.shape)
print("Columns:", df.columns.tolist())
print("\nMissing values:\n", df.isna().sum())
print("\nSample rows:\n", df.head(3))

# 3. Inspect language and target label distributions (adjust column names if needed)
for col in ["language", "queue", "priority"]:
    if col in df.columns:
        print(f"\n--- {col} ---")
        print(df[col].value_counts(dropna=False))