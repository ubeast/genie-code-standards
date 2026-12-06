---
name: create-package
description: Turn notebook code into a reusable, installable Python package (wheel). Use when the user asks to create, structure, build or publish a Python package or library.
---

# Create a Python package

Follow these steps when the user asks for a package. Confirm the package name and where it should live before creating files.

## 1. Layout

Create this structure in a Git folder:

```
<package-name>/
├── pyproject.toml
├── README.md
├── src/
│   └── <package_name>/
│       ├── __init__.py
│       └── <module>.py
└── tests/
    └── test_<module>.py
```

- Use the `src/` layout so tests run against the installed package, not loose files.
- Move only reusable logic into the package. Keep notebook-specific steps (reading parameters, displaying results) in the notebook.

## 2. pyproject.toml

- Use a standard build backend (for example `setuptools` or `hatchling`).
- Include name, version, description, `requires-python` matching the cluster's Python version, and pinned dependencies.
- Do not list libraries already provided by the Databricks runtime (such as `pyspark`) as dependencies unless the user asks.

## 3. Code rules

- Type hints on every function, including return types.
- Docstrings on every public function and module.
- No hardcoded settings or secrets. Take values as function arguments; read secrets in the notebook with `dbutils.secrets.get` and pass them in.
- Do not call `dbutils` or `display` inside the package; keep it plain Python and PySpark so it can be tested.

## 4. README

Explain what the package does, how to install it, a short usage example, and how to run the tests. Write for a developer with no context.

## 5. Tests

- Add `pytest` tests for each public function.
- Use small in-memory sample data; never real or sensitive data.

## 6. Build and install

- Build a wheel (for example with `python -m build`).
- Store it in a Unity Catalog volume and install with `%pip install /Volumes/.../<wheel>.whl`, or attach it as a cluster or job library.
- Bump the version for every change that is installed somewhere.
- Use `uv` only if the user confirms it is available in the workspace.
