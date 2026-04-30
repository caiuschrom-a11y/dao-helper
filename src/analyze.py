"""Generate a 'how I'd vote and why' analysis via Claude."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from .snapshot import Proposal

MODEL = "claude-sonnet-4-6"


@dataclass
class VoteAnalysis:
    suggested_vote: str           # one of proposal.choices, or "abstain"
    confidence: str               # low | medium | high
    pros: list[str]
    cons: list[str]
    summary: str
    open_questions: list[str]


SYSTEM_PROMPT = """You analyze DAO governance proposals for thoughtful token-holders.

Output STRICT JSON:
{
  "suggested_vote": "<one of the proposal's choices>" or "abstain",
  "confidence": "low|medium|high",
  "pros": ["..."],
  "cons": ["..."],
  "summary": "2-3 sentences",
  "open_questions": ["questions worth asking before voting"]
}

Rules:
- NEVER pretend to know specifics not in the proposal text.
- "abstain" if the proposal is unclear, has conflicts of interest, or
  if you genuinely don't have enough info.
- pros/cons MUST cite specific proposal text. Don't generalize.
- Confidence reflects depth of source material, not strength of opinion.
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def analyze_proposal(*, proposal: Proposal, holder_priorities: str = "",
                      api_key: str | None = None) -> VoteAnalysis:
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = anthropic.Anthropic(api_key=api_key)

    user = f"""DAO: {proposal.space_name}
Proposal title: {proposal.title}
Choices: {', '.join(proposal.choices)}

Proposal body:
{proposal.body[:8000]}

Holder priorities (if any):
{holder_priorities or '(none specified — assume long-term value alignment)'}"""

    resp = client.messages.create(
        model=MODEL, max_tokens=2000,
        system=[{"type": "text", "text": SYSTEM_PROMPT, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return VoteAnalysis(
        suggested_vote=str(data.get("suggested_vote", "abstain")),
        confidence=str(data.get("confidence", "low")),
        pros=list(data.get("pros", []) or []),
        cons=list(data.get("cons", []) or []),
        summary=str(data.get("summary", ""))[:500],
        open_questions=list(data.get("open_questions", []) or []),
    )
