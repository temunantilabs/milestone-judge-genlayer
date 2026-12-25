# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
from genlayer import *
import json

# MilestoneJudge v0.1.0: subjective acceptance adjudication for freelance / agent work.
# A client fixes acceptance criteria once. A worker submits evidence (text and
# links). AI-validator consensus judges whether the evidence satisfies every
# criterion and records a verdict other systems can act on (release escrow,
# grant access, pay an invoice). The contract itself never holds funds.

MAX_CRITERIA_CHARS = 2000
MAX_EVIDENCE_CHARS = 4000
VALID_VERDICTS = ("accepted", "rejected", "needs_more_evidence")


def normalize_verdict(raw: str) -> str:
    """Map free-form LLM output to a strict verdict enum (deterministic)."""
    text = (raw or "").strip().lower()
    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            text = str(parsed.get("verdict", "")).strip().lower()
    except Exception:
        pass
    for verdict in VALID_VERDICTS:
        if text == verdict:
            return verdict
    if "needs_more" in text or "more evidence" in text or "insufficient" in text:
        return "needs_more_evidence"
    if "accept" in text:
        return "accepted"
    if "reject" in text:
        return "rejected"
    return "needs_more_evidence"


class MilestoneJudge(gl.Contract):
    client: Address
    criteria: str
    criteria_locked: bool
    worker: Address
    evidence: str
    verdict: str
    judged: bool

    def __init__(self):
        self.client = gl.message.sender_address
        self.criteria = ""
        self.criteria_locked = False
        self.worker = gl.message.sender_address
        self.evidence = ""
        self.verdict = ""
        self.judged = False

    @gl.public.write
    def set_criteria(self, criteria: str) -> None:
        assert gl.message.sender_address == self.client, "only client sets criteria"
        assert not self.criteria_locked, "criteria already locked"
        assert 0 < len(criteria) <= MAX_CRITERIA_CHARS, "criteria length"
        self.criteria = criteria
        self.criteria_locked = True

    @gl.public.write
    def submit_evidence(self, evidence: str) -> None:
        assert self.criteria_locked, "criteria not set yet"
        assert not self.judged, "already judged"
        assert 0 < len(evidence) <= MAX_EVIDENCE_CHARS, "evidence length"
        self.worker = gl.message.sender_address
        self.evidence = evidence

    @gl.public.write
    def judge(self) -> None:
        assert self.criteria_locked, "criteria not set yet"
        assert len(self.evidence) > 0, "no evidence submitted"
        assert not self.judged, "already judged"
        criteria = self.criteria
        evidence = self.evidence

        def fn() -> str:
            return evidence

        raw = gl.eq_principle.prompt_non_comparative(
            fn,
            task=(
                "Judge whether the submitted evidence satisfies EVERY acceptance "
                "criterion below. Evidence must be specific and verifiable, not a "
                "vague claim. Answer with exactly one word: 'accepted' if every "
                "criterion is clearly met, 'rejected' if any criterion is clearly "
                "not met, or 'needs_more_evidence' if the evidence is too thin to "
                "decide. ACCEPTANCE CRITERIA: " + criteria
            ),
            criteria=(
                "The verdict must follow the fixed acceptance criteria, require "
                "specific verifiable evidence for each criterion, and be exactly "
                "one of: accepted, rejected, needs_more_evidence."
            ),
        )
        self.verdict = normalize_verdict(raw)
        self.judged = True

    @gl.public.view
    def get_state(self) -> dict:
        return {
            "client": str(self.client),
            "criteria": self.criteria,
            "criteria_locked": self.criteria_locked,
            "worker": str(self.worker),
            "evidence": self.evidence,
            "verdict": self.verdict,
            "judged": self.judged,
        }
