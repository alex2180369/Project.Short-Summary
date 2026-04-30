"""Site analysis API routes."""

from __future__ import annotations

import re
from urllib.parse import unquote, urlparse
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from app.services.llm_client import LLMClient

router = APIRouter()
client = LLMClient(base_url=None, api_key=None)

TAG_RE = re.compile(r"<[^>]+>")
WHITESPACE_RE = re.compile(r"\s+")
REQUEST_HEADERS = {
    "User-Agent": "AgentAIShortSummaryBot/1.0 (contact: support@example.com)",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "ru,en;q=0.9",
}


class AnalyzeSiteRequest(BaseModel):
    url: HttpUrl


class AnalyzeSiteResponse(BaseModel):
    final_analysis: dict[str, Any]


def _extract_text_from_html(html: str) -> str:
    """Extract readable text from HTML."""
    no_tags = TAG_RE.sub(" ", html)
    normalized = WHITESPACE_RE.sub(" ", no_tags).strip()
    return normalized[:12000]


def _fetch_page_text(url: str) -> str:
    """Fetch page html with browser-like headers and extract readable text."""
    parsed = urlparse(url)
    if "wikipedia.org" in parsed.netloc:
        wiki_text = _fetch_wikipedia_extract(parsed)
        if wiki_text:
            return wiki_text[:12000]

    with httpx.Client(
        timeout=25.0,
        follow_redirects=True,
        headers=REQUEST_HEADERS,
    ) as fetch_client:
        response = fetch_client.get(url)
        response.raise_for_status()
        return _extract_text_from_html(response.text)


def _fetch_wikipedia_extract(parsed_url: Any) -> str:
    """Fetch clean page extract via Wikipedia API."""
    title = parsed_url.path.replace("/wiki/", "", 1).strip("/")
    if not title:
        return ""

    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": "1",
        "titles": unquote(title),
        "format": "json",
        "redirects": "1",
    }
    api_url = f"{parsed_url.scheme}://{parsed_url.netloc}/w/api.php"
    response = httpx.get(api_url, params=params, headers=REQUEST_HEADERS, timeout=25.0)
    response.raise_for_status()
    pages = response.json().get("query", {}).get("pages", {})
    first_page = next(iter(pages.values()), {})
    return first_page.get("extract", "")


@router.post("/analyze-site", response_model=AnalyzeSiteResponse)
def analyze_site(payload: AnalyzeSiteRequest) -> AnalyzeSiteResponse:
    """Fetch site content and return structured LLM analysis."""
    try:
        page_text = _fetch_page_text(str(payload.url))
        if not page_text:
            raise HTTPException(status_code=400, detail="Не удалось извлечь текст страницы.")
    except httpx.HTTPError as error:
        raise HTTPException(status_code=400, detail=f"Ошибка загрузки страницы: {error}") from error

    system_prompt = (
        "Ты аналитик сайтов. Проанализируй текст страницы и верни только JSON."
    )
    json_standard = (
        '{"summary":"string","main_topics":["string"],"examples":["string"],'
        '"conclusion":"string"}'
    )
    user_prompt = (
        "Сделай структурированный анализ текста страницы. "
        "Текст:\n"
        f"{page_text}"
    )

    try:
        analysis = client.chat_json(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_standard=json_standard,
        )
        return AnalyzeSiteResponse(final_analysis=analysis)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {error}") from error
