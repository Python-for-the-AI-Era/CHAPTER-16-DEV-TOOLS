# CHAPTER 16 — DEV TOOLS

A comprehensive collection of Python development tools covering CLI frameworks, testing strategies, code quality, and modern development workflows.

## 📁 Project Structure

```
CHAPTER 16 — DEV TOOLS/
├── click_typer.py            # CLI development with Click and Typer
├── pytest_complete.py       # Comprehensive testing strategies
├── devtools_complete.sh     # Code quality tools and workflows
└── README.md                # This file
```

## 🚀 Features

### CLI Development
- **Click**: Decorator-based CLI framework with rich features
- **Typer**: Type-based CLI framework (FastAPI for CLIs)
- **Command Structure**: Groups, subcommands, and argument handling

### Testing Strategies
- **pytest**: Modern testing framework with fixtures and parametrization
- **Mocking**: Unit and async mocking with unittest.mock
- **Property-based Testing**: Hypothesis for exhaustive testing

### Code Quality
- **ruff**: Ultra-fast linter and formatter (replaces flake8+isort+black)
- **mypy**: Static type checking for Python
- **pre-commit**: Git hooks for quality enforcement

### Development Workflows
- **pyproject.toml**: Modern Python project configuration
- **Build & Publish**: Package creation and PyPI publishing
- **CI/CD Integration**: Automated quality checks

## 📋 Usage Examples

### CLI Development (`click_typer.py`)
```python
import click, typer
from typing import Optional, List
from pathlib import Path

# Click — decorator-based CLI
@click.group()
@click.option("--verbose", is_flag=True, envvar="APP_VERBOSE")
@click.pass_context
def cli(ctx, verbose):
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose

@cli.command()
@click.argument("filename", type=click.Path(exists=True, path_type=Path))
@click.option("--output", "-o", type=click.Path(), default="out.json", show_default=True)
@click.option("--format", type=click.Choice(["json","csv","parquet"]), default="json")
@click.option("--limit", type=int, default=None)
@click.option("--tags", multiple=True)          # --tags a --tags b → ("a", "b")
@click.confirmation_option(prompt="Are you sure?")
@click.pass_context
def process(ctx, filename, output, format, limit, tags):
    click.echo(f"Processing {filename}")
    click.secho("Done!", fg="green", bold=True)
    with click.progressbar(items, label="Processing") as bar:
        for item in bar: process_item(item)

# Typer — types-based CLI (FastAPI for CLIs)
app = typer.Typer(help="Vaultryn Admin CLI")

@app.command()
def create_user(
    name: str,
    email: str,
    role: str = "user",
    admin: bool = typer.Option(False, "--admin", "-a", help="Make admin"),
    tags: Optional[List[str]] = typer.Option(None),
):
    typer.echo(f"Creating {name} ({email})")
    typer.secho("Created!", fg=typer.colors.GREEN)

@app.command()
def delete_user(user_id: int, force: bool = False):
    if not force:
        typer.confirm("Are you sure?", abort=True)
    do_delete(user_id)

# Testing Click commands
from click.testing import CliRunner
runner = CliRunner()
result = runner.invoke(cli, ["process", "data.csv", "--format", "json"])
assert result.exit_code == 0
```

### Testing Strategies (`pytest_complete.py`)
```python
import pytest
from unittest.mock import patch, MagicMock, AsyncMock

# Fixtures
@pytest.fixture
def db_session():
    session = create_test_session()
    yield session
    session.rollback()       # cleanup after test
    session.close()

@pytest.fixture(scope="module")   # shared across module
def test_client():
    return TestClient(app)

@pytest.fixture(params=["admin", "user", "viewer"])  # parametrized fixture
def role(request):
    return request.param

@pytest.fixture(autouse=True)    # runs before EVERY test in scope
def clean_redis():
    redis_client.flushdb()
    yield

# Parametrize
@pytest.mark.parametrize("email,valid", [
    ("good@example.com", True),
    ("bad-email", False),
    ("@no-local.com", False),
    ("", False),
])
def test_email_validation(email, valid):
    assert is_valid_email(email) == valid

# Marks
@pytest.mark.skip(reason="not implemented")
@pytest.mark.xfail(strict=True)            # expected to fail
@pytest.mark.skipif(sys.platform=="win32", reason="no Windows")
@pytest.mark.slow                            # custom mark (register in pytest.ini)
def test_something(): ...

# Mocking
def test_send_email(mocker):
    mock_smtp = mocker.patch("myapp.utils.smtplib.SMTP")
    send_welcome_email("user@example.com")
    mock_smtp.return_value.__enter__.return_value.sendmail.assert_called_once()

@pytest.mark.asyncio
async def test_async_endpoint(async_client):
    with patch("myapp.services.external_api", new_callable=AsyncMock) as mock:
        mock.return_value = {"status": "ok"}
        response = await async_client.post("/process")
        assert response.status_code == 200

# conftest.py — shared fixtures
# conftest.py at project root — auto-loaded by pytest
# Fixtures defined here are available to all tests

# pytest.ini / pyproject.toml config
# [tool.pytest.ini_options]
# testpaths = ["tests"]
# markers = ["slow: slow tests", "integration: needs external services"]
# addopts = "--strict-markers -v --cov=myapp --cov-report=html"
# asyncio_mode = "auto"  # pytest-asyncio 0.21+

# Hypothesis — property-based testing
from hypothesis import given, settings, strategies as st

@given(
    st.text(min_size=1),
    st.integers(min_value=0, max_value=1000),
)
@settings(max_examples=200)
def test_user_serialization(name, score):
    user = User(name=name, score=score)
    data = user.model_dump()
    restored = User(**data)
    assert restored.name == user.name
    assert restored.score == user.score
```

### Code Quality Tools (`devtools_complete.sh`)
```bash
# ruff — ultra-fast linter + formatter (replaces flake8+isort+black)
ruff check .                    # lint
ruff check --fix .              # auto-fix safe issues
ruff format .                   # format (black-compatible)

# pyproject.toml ruff config
# [tool.ruff.lint]
# select = ["E","F","I","N","UP","B","SIM"]
# ignore = ["E501"]  # line too long
# [tool.ruff.format]
# line-length = 100

# mypy — static type checker
mypy src/ --strict --ignore-missing-imports
# [tool.mypy]
# strict = true
# ignore_missing_imports = true
# disallow_untyped_defs = true

# pre-commit — enforce quality on every commit
# .pre-commit-config.yaml
# repos:
#   - repo: https://github.com/astral-sh/ruff-pre-commit
#     hooks: [{id: ruff, args: [--fix]}, {id: ruff-format}]
#   - repo: https://github.com/pre-commit/mirrors-mypy
#     hooks: [{id: mypy}]
#   - repo: https://github.com/pre-commit/pre-commit-hooks
#     hooks: [{id: check-merge-conflict}, {id: debug-statements}]

pre-commit install             # install git hooks
pre-commit run --all-files     # run on everything
pre-commit autoupdate          # update hook versions

# pyproject.toml — full project definition
# [build-system]
# requires = ["hatchling"]
# build-backend = "hatchling.build"
#
# [project]
# name = "vaultryn"
# version = "1.0.0"
# requires-python = ">=3.11"
# dependencies = ["fastapi>=0.111", "sqlalchemy>=2.0"]
#
# [project.scripts]
# vaultryn = "vaultryn.cli:app"  # entrypoint
#
# [project.optional-dependencies]
# dev = ["pytest", "ruff", "mypy"]

python -m build                # create dist/
twine upload dist/*            # publish to PyPI
pip install -e ".[dev]"        # editable + dev deps
```

## 🛠️ Requirements

### CLI Development
- **click**: `pip install click`
- **typer**: `pip install typer[all]`

### Testing
- **pytest**: `pip install pytest pytest-asyncio pytest-cov`
- **hypothesis**: `pip install hypothesis`
- **pytest-mock**: `pip install pytest-mock`

### Code Quality
- **ruff**: `pip install ruff`
- **mypy**: `pip install mypy`
- **pre-commit**: `pip install pre-commit`

### Build & Publish
- **build**: `pip install build`
- **twine**: `pip install twine`

## 📚 Learning Objectives

This codebase demonstrates:

1. **CLI Development**: Building professional command-line interfaces
2. **Testing Mastery**: Fixtures, mocking, and property-based testing
3. **Code Quality**: Linting, formatting, and type checking
4. **Development Workflows**: Pre-commit hooks and CI/CD integration
5. **Project Structure**: Modern pyproject.toml configuration
6. **Package Management**: Building and publishing Python packages
7. **Automation**: Git hooks and automated quality checks

## 🔧 Getting Started

1. Install core dependencies:
   ```bash
   pip install click typer[all] pytest pytest-asyncio pytest-cov
   pip install hypothesis pytest-mock ruff mypy pre-commit
   pip install build twine
   ```

2. Set up pre-commit hooks:
   ```bash
   pre-commit install
   pre-commit run --all-files
   ```

3. Run quality checks:
   ```bash
   ruff check .
   ruff format .
   mypy src/
   pytest tests/
   ```

4. Build and test CLI:
   ```bash
   python click_typer.py --help
   python -m pytest pytest_complete.py
   ```

## 📖 Best Practices Covered

- **CLI Design**: Intuitive command structure and help text
- **Testing Strategy**: Comprehensive test coverage with fixtures
- **Code Quality**: Automated linting and formatting
- **Type Safety**: Static type checking with mypy
- **Git Workflows**: Pre-commit hooks for quality enforcement
- **Project Structure**: Modern pyproject.toml configuration
- **Package Publishing**: Proper build and release processes

## 🚀 Advanced Topics

- **Async Testing**: Testing asynchronous code with pytest-asyncio
- **Property-based Testing**: Exhaustive testing with Hypothesis
- **Mocking Strategies**: Effective use of mocks and patches
- **CLI Testing**: Testing command-line interfaces
- **Performance Testing**: Benchmarking and profiling
- **CI/CD Integration**: GitHub Actions and other CI platforms

## 📋 Development Workflow

### Daily Development
1. Make changes with editor that supports ruff/mypy
2. Pre-commit hooks automatically check quality
3. Run tests locally before pushing
4. Push and let CI run full test suite

### Release Process
1. Update version in pyproject.toml
2. Run full test suite
3. Build package: `python -m build`
4. Publish: `twine upload dist/*`

### Code Review Checklist
- [ ] Tests pass with 100% coverage
- [ ] ruff check passes
- [ ] mypy type checking passes
- [ ] Documentation updated
- [ ] Version bumped if needed

## 🤝 Contributing

This is an educational repository. Feel free to:
- Add more CLI patterns and examples
- Improve testing strategies and fixtures
- Add more code quality tools
- Update documentation with additional workflows
- Share development best practices

---

*Part of a larger educational series on Python development tools and workflows.*

