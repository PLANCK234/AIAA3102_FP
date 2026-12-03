"""Feature-engineering code written by the LLM planner: checks and restricted execution.

The planner may attach Python source to an experiment:

    def transform(df):
        df = df.copy()
        df["ratio"] = df["a"] / (df["b"] + 1)
        return df

`transform` receives the input feature columns (never the labels) and returns the
feature frame the model is trained on. The same code is stored in the model file and
applied to train, validation and test rows alike.

Safety layers (they guard against mistakes of the model, not against a determined
attacker; in-process Python cannot be fully sandboxed):
  1. static AST check: no imports, no dunder/private names, no file, network,
     eval or serialization APIs, only a small set of builtins;
  2. a dry run in a separate, isolated Python process with a time limit
     (`python -I feature_code.py <job dir>`), on a sample of development rows;
  3. execution with restricted globals: only pd, np, re, math and safe builtins.

This module only depends on the standard library, NumPy and pandas, so it can run
as a standalone script in the dry-run process.
"""

from __future__ import annotations

import ast
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

MAX_SOURCE_CHARACTERS = 8000
MAX_OUTPUT_COLUMNS = 400
DRY_RUN_TIMEOUT_SECONDS = 120

SAFE_BUILTIN_NAMES = (
    "abs", "all", "any", "bool", "dict", "enumerate", "filter", "float", "int", "isinstance", "len", "list",
    "map", "max", "min", "range", "reversed", "round", "set", "sorted", "str", "sum", "tuple", "zip",
    "Exception", "KeyError", "TypeError", "ValueError", "None", "True", "False",
)
_BUILTINS = __builtins__ if isinstance(__builtins__, dict) else vars(__builtins__)
SAFE_BUILTINS = {name: _BUILTINS[name] for name in SAFE_BUILTIN_NAMES if name in _BUILTINS}
PROVIDED_MODULES = {"pd": pd, "np": np, "re": re, "math": math}

FORBIDDEN_NAMES = {
    "eval", "exec", "compile", "open", "input", "globals", "locals", "vars", "getattr", "setattr", "delattr",
    "hasattr", "breakpoint", "help", "exit", "quit", "memoryview", "type", "object", "super", "classmethod",
    "staticmethod", "property", "dir", "id", "print",
}
# Attribute names that read/write files, run code from strings or reach interpreter internals.
FORBIDDEN_ATTRIBUTES = {
    "eval", "query", "format", "format_map", "load", "loads", "save", "savez", "savez_compressed", "savetxt",
    "loadtxt", "genfromtxt", "fromfile", "tofile", "fromregex", "memmap", "DataSource", "lib", "ctypeslib",
    "f2py", "testing", "io", "util", "core", "compat", "HDFStore", "ExcelWriter", "ExcelFile", "system",
    "popen", "style", "plot", "hist", "boxplot", "pipe", "agg", "aggregate",
}
ALLOWED_TO_METHODS = {"to_numeric", "to_datetime", "to_timedelta", "to_numpy", "to_list", "to_frame", "to_dict"}
FORBIDDEN_NODES = (
    ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal, ast.ClassDef, ast.AsyncFunctionDef, ast.Await,
    ast.AsyncFor, ast.AsyncWith, ast.With, ast.Yield, ast.YieldFrom,
)


class FeatureCodeError(ValueError):
    """The feature code is not allowed or failed to run."""


# --------------------------------------------------------------------------- #
# Static check
# --------------------------------------------------------------------------- #
def validate_source(source: str) -> ast.Module:
    """Raise FeatureCodeError unless the source passes the static rules."""
    if not isinstance(source, str) or not source.strip():
        raise FeatureCodeError("feature_code must be a non-empty string")
    if len(source) > MAX_SOURCE_CHARACTERS:
        raise FeatureCodeError(f"feature_code is longer than {MAX_SOURCE_CHARACTERS} characters")
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        raise FeatureCodeError(f"Syntax error in feature_code line {error.lineno}: {error.msg}") from None

    has_transform = False
    for statement in tree.body:
        if isinstance(statement, ast.FunctionDef):
            if statement.name == "transform":
                has_transform = True
                if len(statement.args.args) != 1 or statement.args.vararg or statement.args.kwarg:
                    raise FeatureCodeError("transform must take exactly one argument: transform(df)")
        elif isinstance(statement, (ast.Assign, ast.AnnAssign)):
            pass  # module-level constants and lookup tables
        elif isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Constant):
            pass  # docstring
        else:
            raise FeatureCodeError(f"Only function definitions and constants are allowed at module level "
                                   f"(line {statement.lineno})")
    if not has_transform:
        raise FeatureCodeError("feature_code must define transform(df)")

    for node in ast.walk(tree):
        if isinstance(node, FORBIDDEN_NODES):
            raise FeatureCodeError(f"{type(node).__name__} is not allowed (line {getattr(node, 'lineno', '?')})")
        if isinstance(node, ast.Name):
            if node.id.startswith("_") or node.id in FORBIDDEN_NAMES:
                raise FeatureCodeError(f"Name {node.id!r} is not allowed (line {node.lineno})")
        if isinstance(node, ast.Attribute):
            _check_attribute(node.attr, node.lineno)
        if isinstance(node, (ast.FunctionDef, ast.Lambda)):
            for argument in node.args.args + node.args.kwonlyargs:
                if argument.arg.startswith("_"):
                    raise FeatureCodeError(f"Argument {argument.arg!r} is not allowed")
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.startswith("__"):
            raise FeatureCodeError("String constants starting with '__' are not allowed")
    return tree


def _check_attribute(name: str, line: int) -> None:
    if name.startswith("_") or name in FORBIDDEN_ATTRIBUTES or name.startswith("read_"):
        raise FeatureCodeError(f"Attribute .{name} is not allowed (line {line})")
    if name.startswith("to_") and name not in ALLOWED_TO_METHODS:
        raise FeatureCodeError(f"Attribute .{name} is not allowed (line {line}); "
                               f"allowed .to_* methods: {sorted(ALLOWED_TO_METHODS)}")


# --------------------------------------------------------------------------- #
# Execution
# --------------------------------------------------------------------------- #
def compile_transform(source: str):
    tree = validate_source(source)
    namespace = {"__builtins__": dict(SAFE_BUILTINS), **PROVIDED_MODULES}
    exec(compile(tree, "<feature_code>", "exec"), namespace)  # noqa: S102 - restricted, validated source
    return namespace["transform"]


def apply_feature_code(source: str, features: pd.DataFrame) -> pd.DataFrame:
    """Run transform(df) and check the shape of its output. Raises FeatureCodeError."""
    transform = compile_transform(source)
    frame = features.copy().reset_index(drop=True)
    try:
        output = transform(frame)
    except Exception as error:
        raise FeatureCodeError(f"transform raised {type(error).__name__}: {str(error)[:300]}") from None
    return check_output(output, len(features))


def check_output(output, rows: int) -> pd.DataFrame:
    if not isinstance(output, pd.DataFrame):
        raise FeatureCodeError(f"transform must return a pandas DataFrame, got {type(output).__name__}")
    if len(output) != rows:
        raise FeatureCodeError(f"transform returned {len(output)} rows for {rows} input rows; "
                               "rows must not be added, removed or reordered")
    if output.shape[1] == 0 or output.shape[1] > MAX_OUTPUT_COLUMNS:
        raise FeatureCodeError(f"transform must return 1-{MAX_OUTPUT_COLUMNS} columns, got {output.shape[1]}")
    output = output.reset_index(drop=True)
    output.columns = [str(c) for c in output.columns]
    if output.columns.duplicated().any():
        raise FeatureCodeError(f"Duplicate output columns {sorted(set(output.columns[output.columns.duplicated()]))}")
    for name in output.columns:
        series = output[name]
        if isinstance(series.dtype, pd.CategoricalDtype):
            output[name] = series.astype(object)
        elif pd.api.types.is_bool_dtype(series):
            output[name] = series.astype(int)
        elif pd.api.types.is_numeric_dtype(series):
            output[name] = pd.to_numeric(series, errors="coerce").replace([np.inf, -np.inf], np.nan)
        elif pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series):
            output[name] = series.astype(object)
        else:
            raise FeatureCodeError(f"Column {name!r} has unsupported dtype {series.dtype}; "
                                   "return numbers, booleans or strings")
    return output


# --------------------------------------------------------------------------- #
# Isolated dry run
# --------------------------------------------------------------------------- #
def dry_run(source: str, sample: pd.DataFrame, timeout_seconds: int = DRY_RUN_TIMEOUT_SECONDS) -> dict:
    """Run the code in a separate isolated Python process on `sample`.

    Checks that it finishes in time, returns a valid frame, and is row-independent:
    transforming the two halves separately must give the same result as transforming
    all rows at once (otherwise test predictions would depend on the other test rows).
    Returns {"ok": True, "columns": {...}} or {"ok": False, "error": "..."}.
    """
    validate_source(source)
    with tempfile.TemporaryDirectory(prefix="feature_code_") as folder:
        job = Path(folder)
        (job / "code.py").write_text(source, encoding="utf-8")
        sample.reset_index(drop=True).to_pickle(job / "sample.pkl")
        try:
            completed = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), str(job)],
                                       capture_output=True, text=True, timeout=timeout_seconds, cwd=job)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": f"transform did not finish within {timeout_seconds} s on "
                                          f"{len(sample)} rows"}
        result_file = job / "result.json"
        if not result_file.exists():
            tail = (completed.stderr or "").strip().splitlines()[-1:] or ["no output"]
            return {"ok": False, "error": f"dry run crashed: {tail[0][:300]}"}
        return json.loads(result_file.read_text(encoding="utf-8"))


def _dry_run_main(job: Path) -> None:
    """Entry point of the isolated process; writes result.json into the job folder."""
    result: dict
    try:
        source = (job / "code.py").read_text(encoding="utf-8")
        sample = pd.read_pickle(job / "sample.pkl")  # written by the parent process
        whole = apply_feature_code(source, sample)
        half = len(sample) // 2
        parts = pd.concat([apply_feature_code(source, sample.iloc[:half]),
                           apply_feature_code(source, sample.iloc[half:])], ignore_index=True)
        if list(parts.columns) != list(whole.columns):
            raise FeatureCodeError("transform returns different columns for different row subsets")
        if not whole.astype(str).equals(parts.astype(str)):
            raise FeatureCodeError("transform is not row-independent: a row's features change with the other "
                                   "rows in the frame (e.g. statistics computed over df). Each output row must "
                                   "depend only on the same input row.")
        result = {"ok": True, "columns": {c: str(whole[c].dtype) for c in whole.columns}}
    except FeatureCodeError as error:
        result = {"ok": False, "error": str(error)}
    except Exception as error:  # anything unexpected becomes feedback for the planner
        result = {"ok": False, "error": f"{type(error).__name__}: {str(error)[:300]}"}
    (job / "result.json").write_text(json.dumps(result), encoding="utf-8")


if __name__ == "__main__":
    _dry_run_main(Path(sys.argv[1]))
