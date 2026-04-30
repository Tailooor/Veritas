"""Orchestration pipeline: Parser → Researcher → Analyzer."""

import json
from typing import Any

from veritas.agents.parser import parser_agent
from veritas.agents.researcher import researcher_agent
from veritas.agents.analyzer import analyzer_agent
from veritas.models import ComplianceReport


async def run_audit(
    document_text: str,
    company_profile: dict[str, Any],
    region: str,
) -> ComplianceReport:
    """Run the full Veritas multi-agent compliance audit.

    The pipeline follows the architecture outlined in outlines.md:

    1. **Document Parser** – extracts clauses with IDs and intent.
    2. **Legal Researcher** – discovers applicable regulations for the region / sector.
    3. **Gap Analyzer** – cross-references clauses vs. regulations and emits a
       ``ComplianceReport`` with scores, gaps, and suggested rewrites.
    """
    # ------------------------------------------------------------------
    # Step 1 — Parse the document
    # ------------------------------------------------------------------
    parse_result = await parser_agent.run(document_text)
    clauses = parse_result.output.clauses

    # ------------------------------------------------------------------
    # Step 2 — Research applicable regulations
    # ------------------------------------------------------------------
    sector = company_profile.get("sector", "General")
    size = company_profile.get("size", "Unknown")
    research_prompt = (
        f"Region: {region}\n"
        f"Industry Sector: {sector}\n"
        f"Company Size: {size}\n\n"
        f"Find the most relevant and current regulations that apply to this profile."
    )
    research_result = await researcher_agent.run(research_prompt)
    regulations = research_result.output.regulations

    # ------------------------------------------------------------------
    # Step 3 — Analyse gaps
    # ------------------------------------------------------------------
    analysis_context = {
        "company_profile": company_profile,
        "region": region,
        "clauses": [c.model_dump() for c in clauses],
        "regulations": [r.model_dump() for r in regulations],
    }
    analyze_result = await analyzer_agent.run(json.dumps(analysis_context, indent=2))
    report = analyze_result.output

    # Enrich the report with the profile that was used (the model may omit it)
    report.company_profile = company_profile
    return report
