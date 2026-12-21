# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the
project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Project scaffold: uv project with a locked environment, ruff, mypy in strict mode and
  pytest.
- Domain model for test cases, evaluated models, grades and result rows.
- Settings loaded from `.env` and the evaluation config loaded from
  `config/evaluation.toml`, with one shared system prompt and one shared set of sampling
  parameters for every model.
- CSV storage for `casos.csv` and `resultados.csv` that round-trips every cell exactly, and
  a merge that keeps the grades of unchanged answers.
- Append-only JSONL log of raw API exchanges that scrubs credentials before writing.
- The `ChatClient` port and an in-memory fake client for tests.
- The `rtf` command-line application, which registers its command modules as they are added.
- The deliverable CSV files with their header rows, and AI-written demo fixtures in
  `examples/demo/` that are not part of the dataset.
- Makefile, pre-commit hooks, editor config, and a CI workflow that runs the quality gates.
- Project document: `README.md` with the sections of the assignment, the generated blocks
  and the placeholders for the parts reserved for the author.
- Animated banner in light and dark variants.
- Dataset card template (`ficha-dataset.md`) with Hugging Face metadata.
- Documentation: architecture, reproducibility and rubric traceability.
- MIT licence for the code and CC BY 4.0 notice for the data, citation metadata,
  contributing guide, security policy, and issue and pull request templates.

[Unreleased]: https://github.com/obezeq/rumor-to-fact/commits/main
