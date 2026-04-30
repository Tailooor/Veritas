"""FastAPI backend for Veritas.

Exposes a single ``POST /api/audit`` endpoint that runs the full multi-agent
pipeline and returns a structured ``ComplianceReport``.

A future JS frontend (drag-and-drop upload, compliance dashboard, side-by-side
diff view) can consume this endpoint.
"""

from typing import Any

try:
    from fastapi import FastAPI
    from pydantic import BaseModel
    _fastapi_available = True
except Exception:  # pragma: no cover
    _fastapi_available = False
    FastAPI = None  # type: ignore[misc,assignment]

from veritas.pipeline import run_audit
from veritas.providers import get_active_provider_info

if _fastapi_available:
    app = FastAPI(
        title="Veritas Compliance API",
        description="Agentic AI regulatory compliance audits powered by Pydantic AI",
        version="0.1.0",
    )

    @app.on_event("startup")
    async def _startup() -> None:
        info = get_active_provider_info()
        print(
            f"[Veritas API] Provider: {info['provider']} | "
            f"Model: {info['model']} | "
            f"API key configured: {info['api_key_configured']} | "
            f"Retries: {info['retries_enabled']}"
        )

    class AuditRequest(BaseModel):
        document_text: str
        company_profile: dict[str, Any] = {}
        region: str = "European Union"

    class AuditResponse(BaseModel):
        report: dict[str, Any]

    @app.post("/api/audit", response_model=AuditResponse)
    async def audit(request: AuditRequest):
        """Run the full Parser → Researcher → Analyzer pipeline."""
        report = await run_audit(
            document_text=request.document_text,
            company_profile=request.company_profile,
            region=request.region,
        )
        return AuditResponse(report=report.model_dump())
else:  # pragma: no cover
    app = None
