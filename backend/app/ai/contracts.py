from pydantic import BaseModel, Field


class Finding(BaseModel):
    classification: str = Field(pattern="^(fact|calculation|hypothesis|unknown)$")
    statement: str = Field(min_length=1, max_length=2000)
    evidence_refs: list[str] = Field(default_factory=list)


class AgentResult(BaseModel):
    findings: list[Finding]
    unknowns: list[str] = Field(default_factory=list)


def validate_agent_result(value: dict) -> AgentResult:
    result = AgentResult.model_validate(value)
    for finding in result.findings:
        if finding.classification in {"fact", "calculation"} and not finding.evidence_refs:
            raise ValueError("Factual and calculated findings require evidence references")
    return result

