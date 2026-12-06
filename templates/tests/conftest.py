"""Shared pytest setup for this project's tests (team template: copied into every project's tests/ folder).

Gives every test a `spark` session: Databricks' own session when the tests run on a cluster (via the
tests/run_tests notebook), or a small local one when they run in the GitLab pipeline. It also lets tests import
the project's modules, and skips tests marked `@pytest.mark.databricks` when not running on Databricks.
"""

import os
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from pyspark.sql import SparkSession

# Databricks sets this on every cluster and serverless environment; the GitLab pipeline doesn't.
ON_DATABRICKS: bool = "DATABRICKS_RUNTIME_VERSION" in os.environ

# Make the project's own modules importable from tests, whether they sit at the top level or under src/.
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
for import_path in (PROJECT_ROOT / "src", PROJECT_ROOT):
    if import_path.is_dir() and str(import_path) not in sys.path:
        sys.path.insert(0, str(import_path))


@pytest.fixture(scope="session")
def spark() -> Iterator[SparkSession]:
    """Return a Spark session for tests.

    On Databricks this is the cluster's existing session, which must never be stopped. Elsewhere it's a
    single-threaded local session with the web UI off, to keep pipeline runs small and fast.
    """
    if ON_DATABRICKS:
        yield SparkSession.builder.getOrCreate()
        return
    session: SparkSession = (
        SparkSession.builder.master("local[1]")
        .appName("tests")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "1")
        .getOrCreate()
    )
    yield session
    session.stop()


def pytest_configure(config: pytest.Config) -> None:
    """Register the `databricks` marker so pytest doesn't warn about it."""
    config.addinivalue_line(
        "markers", "databricks: needs a Databricks cluster (dbutils, Unity Catalog); skipped elsewhere"
    )


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    """Skip tests marked `@pytest.mark.databricks` when running outside Databricks (for example in GitLab)."""
    if ON_DATABRICKS:
        return
    skip_marker = pytest.mark.skip(reason="needs Databricks; runs in tests/run_tests on a cluster")
    for item in items:
        if "databricks" in item.keywords:
            item.add_marker(skip_marker)
