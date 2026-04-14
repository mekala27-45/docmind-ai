# Contributing to DocMind AI

Thank you for your interest in contributing to DocMind AI! This guide will help you get started.

## Getting Started

1. **Fork the repository** on GitHub.
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/<your-username>/docmind-ai.git
   cd docmind-ai
   ```
3. **Create a feature branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **Install development dependencies**:
   ```bash
   pip install -e ".[dev,all]"
   pre-commit install
   ```

## Development Workflow

### Running Tests

```bash
pytest
# With coverage
pytest --cov=docmind_ai
```

### Linting and Formatting

```bash
# Check for lint issues
ruff check src/ tests/ app/
# Auto-fix lint issues
ruff check --fix src/ tests/ app/
# Format code
ruff format src/ tests/ app/
```

### Pre-commit Hooks

Pre-commit hooks run automatically on `git commit`. To run them manually:

```bash
pre-commit run --all-files
```

## Pull Request Process

1. Ensure your code passes all tests and lint checks.
2. Update documentation if your changes affect public APIs.
3. Add or update tests to cover your changes.
4. Write a clear PR description explaining the **what** and **why**.
5. Link any related issues using `Closes #123` in the PR body.
6. Request a review from a maintainer.

## Code Style

- Follow [PEP 8](https://peps.python.org/pep-0008/) conventions.
- Use type hints for function signatures.
- Write docstrings for public functions and classes.
- Keep functions focused and small.

## Reporting Bugs

Use the [bug report template](https://github.com/mekala27-45/docmind-ai/issues/new?template=bug_report.md) to file issues. Include steps to reproduce, expected behavior, and your environment details.

## Suggesting Features

Use the [feature request template](https://github.com/mekala27-45/docmind-ai/issues/new?template=feature_request.md) to propose new functionality.

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
