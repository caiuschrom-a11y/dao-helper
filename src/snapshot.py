"""Snapshot.org GraphQL client for DAO proposals."""

from __future__ import annotations

from dataclasses import dataclass

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

GRAPHQL = "https://hub.snapshot.org/graphql"


@dataclass
class Proposal:
    id: str
    title: str
    body: str
    state: str            # active | closed | pending
    space_id: str
    space_name: str
    end_unix: int
    choices: list[str]


PROPOSAL_QUERY = """
query Proposals($space: String!, $state: String!) {
  proposals(
    first: 20,
    where: {space: $space, state: $state}
    orderBy: "created", orderDirection: desc
  ) {
    id title body state choices end
    space { id name }
  }
}
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def list_active(space: str) -> list[Proposal]:
    with httpx.Client(timeout=20.0) as c:
        r = c.post(GRAPHQL, json={"query": PROPOSAL_QUERY, "variables": {"space": space, "state": "active"}})
        r.raise_for_status()
        data = r.json().get("data", {})
    out: list[Proposal] = []
    for p in data.get("proposals", []) or []:
        out.append(Proposal(
            id=p["id"],
            title=p["title"],
            body=p.get("body", ""),
            state=p["state"],
            space_id=p["space"]["id"],
            space_name=p["space"].get("name", p["space"]["id"]),
            end_unix=int(p.get("end") or 0),
            choices=list(p.get("choices") or []),
        ))
    return out
