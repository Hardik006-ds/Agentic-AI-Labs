"""ReportPlugin: analyses the clean data and writes the final report (steps 4 and 5)."""
import json
from typing import Annotated

import pandas as pd
from semantic_kernel.functions import kernel_function

from plugins.common import OUTPUT_DIR, check_csv_path


class ReportPlugin:
    @kernel_function(name="analyse_orders", description="Calculate sales and return statistics from a clean CSV.")
    def analyse_orders(self, input_data: Annotated[str, "Path of a cleaned CSV file"]) -> str:
        df = pd.read_csv(check_csv_path(input_data), dtype={"size": str})
        known_sizes = df[df["size"] != "Unknown"].copy()
        known_sizes["is_returned"] = (known_sizes["returned"] == "Yes").astype(int)
        by_size = known_sizes.groupby("size")["is_returned"].mean() * 100
        by_product = df.groupby("product")["order_value"].sum()
        results = {
            "total_orders": int(len(df)),
            "total_revenue": int(df["order_value"].sum()),
            "average_order_value": round(float(df["order_value"].mean()), 2),
            "top_product": str(by_product.idxmax()),
            "overall_return_rate_pct": round(float((df["returned"] == "Yes").mean() * 100), 1),
            "highest_return_size": str(by_size.idxmax()),
            "highest_return_size_rate_pct": round(float(by_size.max()), 1),
        }
        return json.dumps(results)          # the next function receives this text

    @kernel_function(name="generate_report", description="Turn the analysis results into a readable report.")
    def generate_report(self, input_data: Annotated[str, "Analysis results as JSON text"]) -> str:
        try:
            r = json.loads(input_data)
            report = (
                "D2C ORDER ANALYSIS REPORT\n"
                "=========================\n"
                f"Orders analysed      : {r['total_orders']}\n"
                f"Total revenue        : Rs {r['total_revenue']:,}\n"
                f"Average order value  : Rs {r['average_order_value']:,}\n"
                f"Top product          : {r['top_product']}\n"
                f"Overall return rate  : {r['overall_return_rate_pct']}%\n"
                f"Highest returns      : size {r['highest_return_size']} ({r['highest_return_size_rate_pct']}%)\n\n"
                f"Insight: size {r['highest_return_size']} is returned far more often than the average, "
                "so the size chart for this size should be reviewed."
            )
        except (json.JSONDecodeError, KeyError, TypeError):
            raise ValueError("The report step needs the JSON text produced by analyse_orders.")
        (OUTPUT_DIR / "final_report.txt").write_text(report, encoding="utf-8")
        return report
