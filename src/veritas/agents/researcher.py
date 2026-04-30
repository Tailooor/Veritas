"""Agent 2: The Legal Researcher (Targeted RAG / Search)."""

from pydantic_ai import Agent, RunContext

from veritas.models import LegalResearchResult
from veritas.providers import get_model

SYSTEM_PROMPT = (
    "You are a meticulous legal researcher. Based on the region and industry provided, "
    "you must find the most up-to-date regulatory frameworks that apply to the company.\n\n"
    "Rules:\n"
    "1. Prioritise official government websites or verified legal databases.\n"
    "2. For each regulation, provide the exact source URL and a relevant quote.\n"
    "3. Summarise how the regulation applies to the given industry.\n"
    "4. If you cannot find a specific URL, note it clearly.\n\n"
    "Use the search_regulations tool to find current laws."
)

researcher_agent = Agent(
    model=get_model(),
    output_type=LegalResearchResult,
    system_prompt=SYSTEM_PROMPT,
)


@researcher_agent.tool
async def search_regulations(
    ctx: RunContext[None], query: str, region: str
) -> str:
    """Search the web for up-to-date regulations.

    Uses DuckDuckGo (no API key required) by default. If duckduckgo-search is
    not installed, returns a graceful error message so the agent can fall back
    to its internal knowledge.
    """
    try:
        # The package was renamed from duckduckgo-search to ddgs.
        # Suppress the deprecation warning that spams the console.
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            try:
                from ddgs import DDGS  # type: ignore[import-untyped]
            except ImportError:
                from duckduckgo_search import DDGS  # type: ignore[import-untyped]
    except ImportError:
        return (
            "Error: duckduckgo-search / ddgs is not installed. "
            "Install it with 'uv pip install ddgs' or rely on internal knowledge."
        )

    search_query = f"{query} regulation law {region} site:gov OR site:eur-lex.europa.eu"
    try:
        with DDGS() as ddgs:
            results = ddgs.text(search_query, max_results=5)
            if not results:
                return f"No search results found for: {search_query}"
            return "\n\n".join(
                f"Title: {r['title']}\nURL: {r['href']}\nSnippet: {r['body']}"
                for r in results
            )
    except Exception as exc:  # pragma: no cover
        return f"Search error: {exc}. Relying on internal knowledge."
