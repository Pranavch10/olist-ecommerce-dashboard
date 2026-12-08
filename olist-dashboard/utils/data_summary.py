
import pandas as pd

def get_dataset_overview(datasets):

    overview = []

    for name, df in datasets.items():
        overview.append({
            "Dataset": name.replace("_", " ").title(),
            "Rows": df.shape[0],
            "Columns": df.shape[1],
            "Memory Usage (MB)": round(
                df.memory_usage(deep=True).sum() / (1024 ** 2), 2
            )
        })

    return pd.DataFrame(overview)
