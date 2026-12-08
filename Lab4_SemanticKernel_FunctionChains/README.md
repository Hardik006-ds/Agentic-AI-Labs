# Lab 4: Semantic Kernel Service Wrapper with Function Chains

**Name:** Hardik
**Registration number:** 24215210
**Course:** BDA403-6N Agentic AI | CHRIST (Deemed to be University), Delhi NCR

## Problem statement and objectives
An online clothing brand gets raw order data with missing values and wrong entries. Cleaning it and building a report by hand is slow and easy to get wrong. This project automates the whole job: small reusable functions are registered as Microsoft Semantic Kernel plugins, and a service wrapper runs them as a chain, where the output of each function becomes the input of the next.

Objectives:
- Create a Semantic Kernel instance and register native Python functions as plugins.
- Build a service wrapper that runs one function or a whole chain.
- Pass data from one function to the next and show every intermediate result.
- Handle wrong inputs with clear error messages.

No API key, paid service or language model is needed. Everything runs locally.

## Dataset description
`data/orders.csv` has 400 **synthetic** orders for a bottomwear brand (the same dataset I built in Lab 3). Columns: `order_id`, `order_date`, `customer_id`, `city`, `product`, `size`, `quantity`, `unit_price`, `discount_pct`, `order_value`, `payment_mode`, `returned`.

It has 26 missing values (city, size and payment mode) and one wrong price (17990 instead of 1799, an extra zero), so the cleaning functions have real problems to fix. `data/bad_orders.csv` is a tiny file with missing columns, used only to test error handling.

## Installation and execution
```
git clone https://github.com/Hardik006-ds/agentic-ai-labs.git
cd agentic-ai-labs/Lab4_SemanticKernel_FunctionChains
pip install -r requirements.txt
python main.py
```
If `pip` or `python` is not recognised on Windows, use `py -m pip install -r requirements.txt` and `py main.py`.

## Description of the functions
| Plugin | Function | What it does | Output |
|---|---|---|---|
| DataPlugin | `load_orders` | Reads the CSV, checks the required columns and that it is not empty | path of `outputs/step1_loaded.csv` |
| CleaningPlugin | `fill_missing_values` | Fills empty city, size and payment mode with "Unknown" | path of `outputs/step2_filled.csv` |
| CleaningPlugin | `remove_outliers` | Removes rows with an impossible unit price using the IQR method | path of `outputs/step3_cleaned.csv` |
| ReportPlugin | `analyse_orders` | Calculates orders, revenue, average order value, top product and return rates | JSON text |
| ReportPlugin | `generate_report` | Turns the JSON into a readable report and saves it | `outputs/final_report.txt` |

All five functions are normal Python functions marked with the `@kernel_function` decorator, which is what registers them with Semantic Kernel.

## Function chain architecture
![Workflow diagram](workflow_diagram.png)

- **Chain 1, cleaning chain (3 functions):** `load_orders`, then `fill_missing_values`, then `remove_outliers`.
- **Chain 2, full pipeline (5 functions):** the cleaning chain, then `analyse_orders`, then `generate_report`.

Data moves between functions in simple forms: the cleaning functions pass the path of the CSV file they saved, `analyse_orders` passes JSON text, and `generate_report` returns the final report. Every intermediate file is saved in `outputs/`, so each step can be opened and checked.

## Service wrapper functionality
`service_wrapper.py` contains the class `SKServiceWrapper`:
- **Setup:** creates the Semantic Kernel and registers the three plugins.
- **`list_functions()`:** shows the registered plugins and functions.
- **`run_function()`:** runs one function through `kernel.invoke()`.
- **`run_chain()`:** runs a list of steps in order, feeding each output into the next step and printing each intermediate result.
- **Error handling:** if any step fails, the chain stops and raises a clear `ChainError` message with the step name and the real cause, instead of crashing.

## Sample inputs and outputs
Running the full chain on `data/orders.csv`:
```
Step 1: DataPlugin.load_orders             -> outputs/step1_loaded.csv  (400 rows, 26 missing values)
Step 2: CleaningPlugin.fill_missing_values -> outputs/step2_filled.csv  (400 rows, 0 missing values)
Step 3: CleaningPlugin.remove_outliers     -> outputs/step3_cleaned.csv (399 rows, 0 missing values)
Step 4: ReportPlugin.analyse_orders        -> {"total_orders": 399, "total_revenue": 774336, ...}
Step 5: ReportPlugin.generate_report       -> final report
```
Final report (`outputs/final_report.txt`):
```
D2C ORDER ANALYSIS REPORT
=========================
Orders analysed      : 399
Total revenue        : Rs 774,336
Average order value  : Rs 1,940.69
Top product          : Straight Fit Jeans
Overall return rate  : 14.8%
Highest returns      : size 36 (34.1%)

Insight: size 36 is returned far more often than the average, so the size chart for this size should be reviewed.
```

## Testing results and learning outcomes
Tests run by `main.py`:
- **Individual functions:** `load_orders` and `fill_missing_values` were run separately and each saved its own file.
- **Both chains:** the cleaning chain and the full chain ran successfully, and the intermediate results were printed.
- **Manual versus chain:** calling the five functions by hand gave exactly the same report as one `run_chain()` call, but the chain needed one call instead of five.
- **Wrong inputs:** a file that does not exist, an empty input, a file with missing columns, and the report function run out of order each gave a clear error message and no crash.

Learning outcomes:
- I learned how Semantic Kernel plugins and the `@kernel_function` decorator work, and how to run functions with `kernel.invoke()`.
- I learned how a service wrapper keeps the workflow in one place and makes functions reusable.
- I saw how chaining removes manual steps and makes a data workflow repeatable.

## Screenshots
Execution screenshots are in the `screenshots/` folder.

**1. Registered plugins, individual functions and the cleaning chain**

![Plugins and chain 1](screenshots/01_plugins_and_chain1.png)

**2. Full 5-function chain and the final report**

![Full chain and report](screenshots/02_full_chain_and_report.png)

**3. Manual versus chain, and error handling tests**

![Manual vs chain and error tests](screenshots/03_manual_vs_chain_and_error_tests.png)

## Repository structure
```
main.py                 runs the demo: single functions, both chains, comparison and error tests
service_wrapper.py      the Semantic Kernel service wrapper
plugins/                the three plugins (data, cleaning, report) and shared settings
data/                   orders.csv and bad_orders.csv
outputs/                intermediate files and the final report
workflow_diagram.png    function chain diagram
screenshots/            execution screenshots
requirements.txt        libraries
reflection.md           learning reflection
```
