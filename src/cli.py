"""dao-helper CLI."""

from __future__ import annotations

import click

from .analyze import analyze_proposal
from .snapshot import list_active


@click.group()
def cli() -> None:
    """DAO governance research helper."""


@cli.command()
@click.argument("space")
def active(space: str) -> None:
    """List active proposals in a Snapshot space (e.g. 'aave.eth')."""
    props = list_active(space)
    if not props:
        click.echo("(no active proposals)")
        return
    for p in props:
        click.echo(f"  {p.id[:12]}...  {p.title[:80]}")


@cli.command()
@click.argument("space")
@click.option("--priorities", default="")
def digest(space: str, priorities: str) -> None:
    """For each active proposal, produce a vote analysis."""
    for p in list_active(space):
        click.echo(f"\n## {p.title}")
        a = analyze_proposal(proposal=p, holder_priorities=priorities)
        click.echo(f"Suggested vote: **{a.suggested_vote}** (confidence {a.confidence})")
        click.echo(f"\n{a.summary}\n")
        click.echo("Pros:")
        for x in a.pros:
            click.echo(f"  + {x}")
        click.echo("Cons:")
        for x in a.cons:
            click.echo(f"  - {x}")
        if a.open_questions:
            click.echo("Open questions:")
            for q in a.open_questions:
                click.echo(f"  ? {q}")


if __name__ == "__main__":
    cli()
