# ── ruff — ultra-fast linter + formatter (replaces flake8+isort+black) ────
ruff check .                    # lint
ruff check --fix .              # auto-fix safe issues
ruff format .                   # format (black-compatible)

# pyproject.toml ruff config
# [tool.ruff.lint]
# select = ["E","F","I","N","UP","B","SIM"]
# ignore = ["E501"]  # line too long
# [tool.ruff.format]
# line-length = 100

# ── mypy — static type checker ────────────────────────────
mypy src/ --strict --ignore-missing-imports
# [tool.mypy]
# strict = true
# ignore_missing_imports = true
# disallow_untyped_defs = true

# ── pre-commit — enforce quality on every commit ──────────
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

# ── pyproject.toml — full project definition ──────────────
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