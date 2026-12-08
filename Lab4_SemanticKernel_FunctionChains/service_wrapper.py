"""
Service wrapper: one place that creates the Semantic Kernel, registers the plugins
and runs a single function or a whole chain of functions.
"""
import logging
from pathlib import Path

import pandas as pd
from semantic_kernel import Kernel

from plugins.cleaning_plugin import CleaningPlugin
from plugins.data_plugin import DataPlugin
from plugins.report_plugin import ReportPlugin


# Semantic Kernel prints its own error logs; we show our own clear messages instead
logging.getLogger("semantic_kernel").setLevel(logging.CRITICAL)


class ChainError(Exception):
    """Raised when a step in a chain fails."""


def root_cause(error: Exception) -> str:
    """Semantic Kernel wraps errors several times, so dig out the original message."""
    while error.__cause__ is not None:
        error = error.__cause__
    return str(error)


def preview(result: str) -> str:
    """Short text shown for each intermediate result."""
    if result.endswith(".csv"):
        df = pd.read_csv(result, dtype={"size": str})
        missing = int(df[["city", "size", "payment_mode"]].isnull().sum().sum())
        return f"outputs/{Path(result).name}  ({len(df)} rows, {missing} missing values)"
    return result if len(result) < 160 else result[:157] + "..."


class SKServiceWrapper:
    def __init__(self):
        self.kernel = Kernel()                                   # 1. create the kernel
        self.kernel.add_plugin(DataPlugin(), plugin_name="DataPlugin")          # 2. register plugins
        self.kernel.add_plugin(CleaningPlugin(), plugin_name="CleaningPlugin")
        self.kernel.add_plugin(ReportPlugin(), plugin_name="ReportPlugin")

    def list_functions(self):
        return {name: list(plugin.functions) for name, plugin in self.kernel.plugins.items()}

    async def run_function(self, plugin: str, function: str, input_data: str) -> str:
        """Run ONE function through the kernel."""
        try:
            result = await self.kernel.invoke(plugin_name=plugin, function_name=function, input_data=input_data)
        except Exception as error:
            raise ChainError(f"{plugin}.{function} failed: {root_cause(error)}") from None
        return str(result)

    async def run_chain(self, steps: list, first_input: str, show=True) -> str:
        """Run several functions in order. The output of each step becomes the input of the next."""
        data = first_input
        for number, (plugin, function) in enumerate(steps, start=1):
            data = await self.run_function(plugin, function, data)
            if show:
                print(f"  Step {number}: {plugin}.{function}\n     output -> {preview(data)}")
        return data
