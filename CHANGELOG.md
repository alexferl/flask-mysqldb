# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.0] - 2026-12-23

### Added

- Full type hints across the public API, enforced with mypy's `disallow_untyped_defs`.
- Unit tests for configuration validation, connection arguments, cursor classes, and connection lifecycle.
- MariaDB integration test suite using Docker Compose (`make test-integration`).
- mypy, ruff, coverage configuration, and pre-commit hooks.
- GitHub Actions workflows for linting, pre-commit, CodeQL, and dependency auditing.
- Dependabot configuration for uv, GitHub Actions, and pre-commit.
- A PyPI trusted publishing workflow triggered by version tags.

### Changed

- Minimum supported Python version is now 3.11.
- Minimum supported Flask version is now 3.0.3.
- `MYSQL_CHARSET` now defaults to `"utf8mb4"`.
- `MYSQL_USER` and `MYSQL_DB` are required unless `MYSQL_READ_DEFAULT_FILE` is set.
- An empty `MYSQL_PASSWORD` now logs a warning.
- Removed the Flask 1.x and 2.x `_app_ctx_stack` fallback and version detection.
- `MYSQL_CURSORCLASS` is validated against `MySQLdb.cursors`.
- `MYSQL_CUSTOM_OPTIONS` must be a dict.
- Dependencies updated, including Flask 3.1.3, mysqlclient 2.3.2, Werkzeug 3.1.9, and Jinja2 3.1.6.

### Fixed

- `teardown()` now closes the connection and removes it from the application context.
- Invalid cursor classes and custom options now raise clear errors instead of failing with `AttributeError` or `TypeError`.

### Security

- `MYSQL_CHARSET` uses `utf8mb4` by default, avoiding the 3-byte MySQL `utf8` character set.
- Missing required connection settings now fail fast during `init_app()`.
- Empty passwords now produce a warning so passwordless connections are not silent.
- Cursor classes are restricted to real `MySQLdb.cursors` classes.
- `MYSQL_AUTOCOMMIT` remains disabled by default, requiring explicit commits.

[3.0.0]: https://github.com/alexferl/flask-mysqldb/compare/v2.0.0...v3.0.0
