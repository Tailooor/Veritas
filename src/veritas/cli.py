"""CLI entry-point for Veritas."""

import argparse
import asyncio
import json
import sys
from pathlib import Path

from veritas.pipeline import run_audit
from veritas.providers import get_active_provider_info, test_connection


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Veritas — Regulatory Compliance Agent (Pydantic AI)"
    )
    parser.add_argument(
        "--document", "-d", type=Path, default=None,
        help="Path to a plain-text or markdown document to audit",
    )
    parser.add_argument(
        "--region", "-r", default="European Union",
        help="Regulatory region (e.g., 'European Union', 'United States', 'UK')",
    )
    parser.add_argument(
        "--sector", "-s", default="General",
        help="Industry sector (e.g., 'Fintech', 'Healthcare', 'E-commerce')",
    )
    parser.add_argument(
        "--size", default="Small",
        help="Company size (e.g., 'Startup', 'SMB', 'Enterprise')",
    )
    parser.add_argument(
        "--output", "-o", type=Path, default=None,
        help="Optional JSON file to write the report to",
    )
    parser.add_argument(
        "--test-connection", action="store_true",
        help="Verify the configured API key works before running an audit",
    )
    args = parser.parse_args()

    # ------------------------------------------------------------------
    # Always print current configuration
    # ------------------------------------------------------------------
    info = get_active_provider_info()
    print(
        f"[Veritas] Provider: {info['provider']} | "
        f"Model: {info['model']} | "
        f"API key configured: {info['api_key_configured']} | "
        f"Retries: {info['retries_enabled']}"
    )

    # ------------------------------------------------------------------
    # Test mode
    # ------------------------------------------------------------------
    if args.test_connection:
        ok, msg = asyncio.run(test_connection())
        print(f"[Test] {'PASS' if ok else 'FAIL'} — {msg}")
        raise SystemExit(0 if ok else 1)

    # ------------------------------------------------------------------
    # Validate required args for audit mode
    # ------------------------------------------------------------------
    if args.document is None:
        print("Error: --document is required (unless using --test-connection).", file=sys.stderr)
        raise SystemExit(1)

    if not args.document.exists():
        print(f"Error: file not found: {args.document}", file=sys.stderr)
        raise SystemExit(1)

    document_text = args.document.read_text(encoding="utf-8")
    company_profile = {"size": args.size, "sector": args.sector}

    # ------------------------------------------------------------------
    # Run audit with graceful error handling
    # ------------------------------------------------------------------
    try:
        report = asyncio.run(run_audit(document_text, company_profile, args.region))
    except Exception as exc:
        err_str = str(exc).lower()
        if "401" in err_str or "unauthorized" in err_str or "not found" in err_str:
            print(
                f"\n[Error] Authentication failed for '{info['provider']}'. "
                f"Your API key is invalid, expired, or the model string is incorrect.\n"
                f"Details: {exc}\n"
                f"Tip: Run 'uv run veritas --test-connection' to diagnose.",
                file=sys.stderr,
            )
        elif "429" in err_str or "rate limit" in err_str:
            print(
                f"\n[Error] Rate-limited by '{info['provider']}'. "
                f"Wait a moment and try again.\nDetails: {exc}",
                file=sys.stderr,
            )
        elif "connection" in err_str or "timeout" in err_str:
            print(
                f"\n[Error] Network error connecting to '{info['provider']}'.\n"
                f"Details: {exc}",
                file=sys.stderr,
            )
        else:
            print(f"\n[Error] Unexpected error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    report_json = json.dumps(report.model_dump(), indent=2)

    if args.output:
        args.output.write_text(report_json, encoding="utf-8")
        print(f"Report written to {args.output}")
    else:
        print(report_json)


if __name__ == "__main__":
    main()
