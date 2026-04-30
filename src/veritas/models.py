"""Pydantic models for Veritas structured extraction and compliance reporting."""

from typing import Literal, List
from pydantic import BaseModel, Field


class Clause(BaseModel):
    """A single extracted clause from a legal document."""

    clause_id: str = Field(description="Unique identifier, e.g., 'CLAUSE-001'")
    original_text: str = Field(description="The exact text of the clause")
    intent: str = Field(
        description="Legal or operational purpose, e.g., 'Data Retention', 'Liability Limitation'"
    )


class DocumentParseResult(BaseModel):
    """Structured output from Agent 1: The Document Parser."""

    clauses: List[Clause] = Field(description="List of extracted clauses")


class Regulation(BaseModel):
    """A regulatory framework discovered by Agent 2."""

    title: str = Field(description="Official name of the regulation")
    source_url: str = Field(description="URL to the official or verified source")
    summary: str = Field(description="Plain-language summary of the regulation")
    relevant_text: str = Field(
        description="Relevant quote or excerpt from the regulation"
    )


class LegalResearchResult(BaseModel):
    """Structured output from Agent 2: The Legal Researcher."""

    regulations: List[Regulation] = Field(
        description="Applicable regulations for the given region and industry"
    )


class ComplianceGap(BaseModel):
    """A single gap identified by Agent 3."""

    clause_id: str = Field(description="ID of the clause under review")
    status: Literal["Compliant", "Non-Compliant", "Ambiguous"] = Field(
        description="Compliance verdict"
    )
    violated_regulation: str = Field(
        default="",
        description="Specific regulation violated (if Non-Compliant)"
    )
    risk_level: Literal["Low", "Medium", "High"] = Field(
        description="Estimated risk level of the gap"
    )
    reasoning: str = Field(
        description="Detailed explanation citing the exact source URL and quote"
    )
    suggested_rewrite: str = Field(
        description="A fully compliant rewrite of the original clause"
    )
    source_url: str = Field(
        default="",
        description="URL of the regulation used to justify the finding"
    )
    source_quote: str = Field(
        default="",
        description="Exact quote from the regulation"
    )


class ComplianceReport(BaseModel):
    """Final structured output from Agent 3: The Gap Analyzer."""

    company_profile: dict = Field(
        default_factory=dict,
        description="Profile used to contextualize the audit"
    )
    gaps: List[ComplianceGap] = Field(description="Identified compliance gaps")
    overall_score: float = Field(
        ge=0.0, le=100.0, description="Percentage of compliant clauses (0–100)"
    )
    summary: str = Field(
        description="Executive summary of findings and next steps"
    )
