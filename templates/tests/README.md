# Tests

Tests for this project's shared modules. Team standard: see "Testing" in the Genie Code standards.

- **Run them on Databricks:** open `run_tests` and click **Run all**.
- **In GitLab:** the pipeline runs them on every merge request. Tests marked `@pytest.mark.databricks` (they need `dbutils` or Unity Catalog) run only on Databricks.
- **One file per module:** `test_<module>.py`, one or more `test_<what it checks>` functions per function in the module.
- **Data:** small, made-up DataFrames built inside each test with the `spark` fixture. Never real or production data.
- `conftest.py` provides the `spark` fixture and makes the project's modules importable. Don't edit it here; it comes from the team template.
