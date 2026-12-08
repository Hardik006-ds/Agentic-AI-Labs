"""
Lab 4: Semantic Kernel service wrapper with function chains.
Application: automated cleaning and analysis of D2C brand orders.
Run:  python main.py
"""
import asyncio
from pathlib import Path

from plugins.cleaning_plugin import CleaningPlugin
from plugins.data_plugin import DataPlugin
from plugins.report_plugin import ReportPlugin
from service_wrapper import ChainError, SKServiceWrapper

DATA_FILE = str(Path(__file__).parent / "data" / "orders.csv")
BAD_FILE = str(Path(__file__).parent / "data" / "bad_orders.csv")

# The chains: each tuple is (plugin name, function name)
CLEANING_CHAIN = [("DataPlugin", "load_orders"),
                  ("CleaningPlugin", "fill_missing_values"),
                  ("CleaningPlugin", "remove_outliers")]
FULL_CHAIN = CLEANING_CHAIN + [("ReportPlugin", "analyse_orders"),
                               ("ReportPlugin", "generate_report")]


def title(text):
    print("\n" + "=" * 70 + f"\n{text}\n" + "=" * 70)


async def main():
    service = SKServiceWrapper()

    title("1. Registered plugins and functions")
    for plugin, functions in service.list_functions().items():
        print(f"  {plugin}: {functions}")

    title("2. Running individual functions one by one")
    loaded = await service.run_function("DataPlugin", "load_orders", DATA_FILE)
    print("  load_orders ->", "outputs/" + Path(loaded).name)
    filled = await service.run_function("CleaningPlugin", "fill_missing_values", loaded)
    print("  fill_missing_values ->", "outputs/" + Path(filled).name)

    title("3. Function chain 1: cleaning chain (3 functions)")
    await service.run_chain(CLEANING_CHAIN, DATA_FILE)

    title("4. Function chain 2: full pipeline (5 functions)")
    report = await service.run_chain(FULL_CHAIN, DATA_FILE)
    print("\nFINAL REPORT\n" + report)

    title("5. Manual execution versus function chain")
    manual = DataPlugin().load_orders(DATA_FILE)                       # manual: call each function by hand
    manual = CleaningPlugin().fill_missing_values(manual)
    manual = CleaningPlugin().remove_outliers(manual)
    manual = ReportPlugin().analyse_orders(manual)
    manual = ReportPlugin().generate_report(manual)
    print("  Manual result equals chain result:", manual == report)
    print("  Manual needed 5 separate calls; the chain needed 1 call: run_chain(FULL_CHAIN, file).")

    title("6. Testing wrong and unexpected inputs")
    tests = [("File that does not exist", FULL_CHAIN, "data/no_such_file.csv"),
             ("Empty input", FULL_CHAIN, ""),
             ("File with missing columns", FULL_CHAIN, BAD_FILE),
             ("Wrong order of functions (report step first)", [("ReportPlugin", "generate_report")], DATA_FILE)]
    for name, chain, value in tests:
        print(f"\n  Test: {name}")
        try:
            await service.run_chain(chain, value, show=False)
        except ChainError as error:
            print("  Handled error:", error)


if __name__ == "__main__":
    asyncio.run(main())
