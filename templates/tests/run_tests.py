# Databricks notebook source
# MAGIC %md
# MAGIC # Run this project's tests
# MAGIC
# MAGIC **Purpose:** runs every test in this `tests/` folder on the cluster, so the project can be checked before merging.
# MAGIC Genie Code runs it at wrap up; anyone can run it any time.
# MAGIC
# MAGIC **Inputs:** the `test_*.py` files next to this notebook. **Outputs:** a pass/fail report below.
# MAGIC
# MAGIC **How to run:** click **Run all**. If any test fails, the last cell raises an error, so a job or Genie Code
# MAGIC sees the failure. Team template: copied into every project by the new-project skill.

# COMMAND ----------

# MAGIC %pip install pytest==8.3.4
# Pinned so results don't change unexpectedly. It's typed here rather than in a parameter because %pip lines can't
# read Python variables. Raise it deliberately, in the team template.

# COMMAND ----------

import sys
from pathlib import Path

import pytest

# Notebooks in Git folders run with the notebook's own folder as the working directory, which is tests/.
TESTS_DIR: Path = Path.cwd()

# pytest's exit code when it finds no tests: reported as a warning rather than a failure.
NO_TESTS_COLLECTED: int = 5

# Don't write __pycache__ or pytest cache files into the Git folder.
sys.dont_write_bytecode = True

exit_code: int = int(pytest.main([str(TESTS_DIR), "-v", "-p", "no:cacheprovider"]))

# COMMAND ----------

if exit_code == NO_TESTS_COLLECTED:
    print("WARNING: no tests found. Shared modules must have tests (hard rule 13).")
elif exit_code != 0:
    raise RuntimeError(f"Tests FAILED (pytest exit code {exit_code}). See the report above. Do not merge.")
else:
    print("All tests PASSED.")
