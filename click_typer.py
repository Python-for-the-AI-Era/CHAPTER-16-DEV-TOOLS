import click, typer
from typing import Optional, List
from pathlib import Path

# ── Click — decorator-based CLI ────────────────────────────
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

# ── Typer — types-based CLI (FastAPI for CLIs) ─────────────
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