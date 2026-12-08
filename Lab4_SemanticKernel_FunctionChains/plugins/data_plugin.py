"""DataPlugin: loads and validates the raw data (step 1 of the chain)."""
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from plugins.common import OUTPUT_DIR, REQUIRED_COLUMNS, check_csv_path


class DataPlugin:
    @kernel_function(name="load_orders", description="Load the orders CSV, check its columns and save a copy.")
    def load_orders(self, input_data: Annotated[str, "Path of the orders CSV file"]) -> str:
        path = check_csv_path(input_data)
        df = pd.read_csv(path, dtype={"size": str})
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
        if missing_cols:
            raise ValueError(f"The file is missing required columns: {missing_cols}")
        if df.empty:
            raise ValueError("The file has no rows.")
        out = OUTPUT_DIR / "step1_loaded.csv"
        df.to_csv(out, index=False)
        return str(out)          # the next function receives this path
