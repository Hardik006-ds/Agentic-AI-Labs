"""CleaningPlugin: fixes missing values and removes impossible prices (steps 2 and 3)."""
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from plugins.common import OUTPUT_DIR, check_csv_path


class CleaningPlugin:
    @kernel_function(name="fill_missing_values", description="Fill empty city, size and payment_mode with 'Unknown'.")
    def fill_missing_values(self, input_data: Annotated[str, "Path of a CSV file"]) -> str:
        df = pd.read_csv(check_csv_path(input_data), dtype={"size": str})
        for column in ["city", "size", "payment_mode"]:
            df[column] = df[column].fillna("Unknown")
        out = OUTPUT_DIR / "step2_filled.csv"
        df.to_csv(out, index=False)
        return str(out)

    @kernel_function(name="remove_outliers", description="Remove rows whose unit_price is an outlier (IQR method).")
    def remove_outliers(self, input_data: Annotated[str, "Path of a CSV file"]) -> str:
        df = pd.read_csv(check_csv_path(input_data), dtype={"size": str})
        q1, q3 = df["unit_price"].quantile(0.25), df["unit_price"].quantile(0.75)
        iqr = q3 - q1
        lower, upper = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        cleaned = df[(df["unit_price"] >= lower) & (df["unit_price"] <= upper)]
        out = OUTPUT_DIR / "step3_cleaned.csv"
        cleaned.to_csv(out, index=False)
        return str(out)
