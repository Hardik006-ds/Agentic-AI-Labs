"""Small shared settings used by all plugins."""
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

REQUIRED_COLUMNS = ["order_id", "customer_id", "city", "product", "size",
                    "quantity", "unit_price", "order_value", "payment_mode", "returned"]


def check_csv_path(path_text: str) -> Path:
    """Make sure the input is a path to an existing CSV file."""
    if not path_text or not str(path_text).strip():
        raise ValueError("Input is empty. Expected the path of a CSV file.")
    path = Path(str(path_text).strip())
    if path.suffix.lower() != ".csv" or not path.exists():
        raise ValueError(f"CSV file not found: {path}")
    return path
