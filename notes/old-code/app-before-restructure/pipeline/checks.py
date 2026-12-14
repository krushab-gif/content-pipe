"""Deterministic checks. Same-model reviewers share blind spots; these do not."""

from __future__ import annotations

import asyncio
import ipaddress
import re
import socket
import urllib.error
import urllib.request
from typing import Any
from urllib.parse import urlparse

URL_RE = re.compile(r"https?://[^\s)\]>\"']+")
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")

BANNED_PHRASES = [
    "in today's fast-paced", "increasingly complex landscape", "navigating the complexities",
    "it's important to note", "it is important to note", "it is worth noting", "at its core",
    "let's dive in", "let's explore", "this is where irys comes in", "enter irys",
    "the good news?", "the bottom line?", "but here's the thing", "here's the catch",
    "game-changer", "game-changing", "revolutionary", "cutting-edge", "powerful platform",
    "seamless", "effortless", "unlock", "empower", "delve", "realm", "journey", "robust",
    "key takeaways", "whether you're a founder",
]
BANNED_WORDS = {"landscape", "leverage"}  # whole-word matches only
MAX_EM_DASHES = 4
UNVERIFIABLE_STATUS = {401, 403, 405, 429, 999}  # sites that block bots; cannot judge


def block_text(block: dict[str, Any]) -> str:
    if block["type"] == "bullets":
        return "\n".join(block.get("items", []))
    return block.get("text", "")


def lint(title: str, blocks: list[dict[str, Any]]) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    full = "\n".join([title] + [block_text(b) for b in blocks])
    lowered = full.lower()
    for phrase in BANNED_PHRASES:
        if phrase in lowered:
            findings.append({"severity": "must_fix", "quote": phrase, "problem": "Banned AI-marker phrase."})
    for word in BANNED_WORDS:
        if re.search(rf"\b{word}\b", lowered):
            findings.append({"severity": "should_fix", "quote": word, "problem": "Discouraged word; use a plainer one."})
    dashes = full.count("—")
    if dashes > MAX_EM_DASHES:
        findings.append({"severity": "should_fix", "quote": "—", "problem": f"{dashes} em dashes; limit is {MAX_EM_DASHES}."})
    if re.search(r"\birys\b", title, re.I):
        findings.append({"severity": "must_fix", "quote": title, "problem": "Title must name the reader's job, not Irys."})
    for b in blocks:
        if b["type"] == "heading" and re.match(r"\s*(how\s+)?irys\b", b.get("text", ""), re.I):
            findings.append({"severity": "should_fix", "quote": b["text"], "problem": "Heading is about Irys, not the reader's job."})
    for stat in re.finditer(r"\b(most|many)\s+(startups|founders|companies|businesses)\b", lowered):
        findings.append({"severity": "must_fix", "quote": stat.group(0), "problem": "Unsupported generalisation."})
    return findings


def urls_in_blocks(blocks: list[dict[str, Any]]) -> set[str]:
    found: set[str] = set()
    for b in blocks:
        found.update(m.rstrip(".,;") for m in URL_RE.findall(block_text(b)))
    return found


def normalize_url(url: str) -> str:
    return url.strip().split("#")[0].rstrip("/").lower()


def unknown_urls(blocks: list[dict[str, Any]], allowed: set[str]) -> list[dict[str, str]]:
    known = {normalize_url(u) for u in allowed}
    return [
        {"severity": "must_fix", "quote": url, "problem": "URL is not in the source ledger."}
        for url in sorted(urls_in_blocks(blocks))
        if normalize_url(url) not in known
    ]


def _public_host(url: str) -> bool:
    """Refuse loopback/private targets so a model-chosen URL cannot probe the local network."""
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(parsed.hostname, None)}
    except OSError:
        return False
    return all(ipaddress.ip_address(a).is_global for a in addresses)


def _fetch_status(url: str) -> tuple[int | None, str]:
    if not _public_host(url):
        return None, "unresolvable or non-public host"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (irys-content-pipeline link check)"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:  # noqa: S310 - scheme checked above
            return response.status, ""
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return None, type(exc).__name__


async def check_urls(urls: set[str]) -> list[dict[str, str]]:
    ordered = sorted(urls)
    results = await asyncio.gather(*(asyncio.to_thread(_fetch_status, u) for u in ordered))
    findings: list[dict[str, str]] = []
    for url, (status, note) in zip(ordered, results):
        if status is not None and status < 400:
            continue
        if status in UNVERIFIABLE_STATUS:
            findings.append({"severity": "note", "quote": url, "problem": f"Could not verify automatically (HTTP {status}); check by hand."})
        else:
            findings.append({"severity": "must_fix", "quote": url, "problem": f"Cited URL did not resolve ({status or note})."})
    return findings
