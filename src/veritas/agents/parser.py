"""Agent 1: The Document Parser (Structured Extraction)."""

from pydantic_ai import Agent

from veritas.models import DocumentParseResult
from veritas.providers import get_model

SYSTEM_PROMPT = (
    "You are an expert legal-document parser. Your job is to take a company's "
    "internal document (Privacy Policy, Terms of Service, Employee Handbook, etc.) "
    "and break it down into distinct clauses.\n\n"
    "For each clause, extract:\n"
    "- clause_id: A unique identifier (e.g., 'CLAUSE-001')\n"
    "- original_text: The exact text of the clause\n"
    "- intent: The legal or operational purpose (e.g., 'Data Retention', "
    "'Liability Limitation', 'User Consent')\n\n"
    "Be precise and preserve the legal meaning. Do not summarise excessively."
)

parser_agent = Agent(
    model=get_model(),
    output_type=DocumentParseResult,
    system_prompt=SYSTEM_PROMPT,
)
