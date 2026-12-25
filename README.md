# MilestoneJudge — subjective acceptance adjudication on GenLayer

Freelance and agent work has a missing primitive: a neutral judge for
"was this milestone actually delivered as agreed?" Escrow contracts can move
money, but they cannot read evidence. MilestoneJudge is an Intelligent
Contract that can.

## How it works

1. **Client locks criteria once** — `set_criteria(criteria)` stores the
   acceptance criteria immutably (only the deploying client, only once).
2. **Worker submits evidence** — `submit_evidence(evidence)` records specific,
   verifiable evidence: links, hashes, test output, delivery notes.
3. **AI validators judge** — `judge()` runs the non-comparative Equivalence
   Principle: the leader LLM evaluates the evidence against every fixed
   criterion, validators check the verdict against the same criteria.
4. **Strict verdict enum** — output is normalized deterministically to
   `accepted`, `rejected`, or `needs_more_evidence`, so other systems
   (escrow release, invoice payment, access grant) can act on it safely.

The contract never holds funds. It is a pure adjudication oracle: verdict in,
decision out. What happens with the verdict is the integrating system's job.

## Why GenLayer

Acceptance is inherently subjective: "responsive landing page with working
checkout" cannot be reduced to a hash. GenLayer's Optimistic Democracy lets
validators reach consensus over that judgment trustlessly, which is exactly
the gap in the agentic-commerce stack (payments and identity exist; dispute
resolution does not).

## Safety properties

- Criteria are locked before evidence exists, so goalposts cannot move.
- Empty criteria/evidence are rejected, so nothing is vacuously accepted.
- Thin or vague evidence yields `needs_more_evidence`, never `accepted`.
- Verdict normalization is deterministic and unit-tested
  (`tests/test_normalize_verdict.py`, 9 cases).
- One judgment per deployment: no re-rolling until the answer changes.

## Deployment

- Network: GenLayer Studionet (chain 61999)
- Contract: `0x501785CaCaF2BDAA4356237027a61f6aa81523d9`
- Deploy tx: `0xcf201996b02de52651b1c583f96ab4def3025c6ef09e482bdfa5b748fbe81503`
- Verified: `get_state()` read back successfully after deployment.

## Files

- `contracts/milestone_judge.py` — the Intelligent Contract
- `tests/test_normalize_verdict.py` — deterministic verdict-normalization tests

## Roadmap

- Multi-milestone deployments with per-milestone criteria sets
- Evidence URL fetching inside the judging step
- Optional appeal round with a bond
- Escrow integration example (verdict-gated release)
