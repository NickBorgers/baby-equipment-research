#!/usr/bin/env python3
"""PreToolUse hook: block automated reads of sites the repo forbids.

Rules (see AGENTS.md and .claude/agents/researcher.md):
- Consumer Reports is read only through Nick's proxy with `curl -sL`.
- reddit.com and amazon.com are never read with any automated tool.

Exit 2 blocks the call and shows stderr to Claude. Any other problem
(bad JSON, odd input) exits 0, so the hook never wedges normal work.
"""

from __future__ import annotations

import json
import re
import sys
from urllib.parse import urlparse

PROXY = "https://consumer-reports.featherback-mermaid.ts.net/"

URL_TOOLS = {
    "WebFetch",
    "mcp__firecrawl__firecrawl_scrape",
    "mcp__firecrawl__firecrawl_map",
}
SEARCH_TOOL = "mcp__firecrawl__firecrawl_search"

CR_MESSAGE = (
    "Blocked: never read consumerreports.org directly. Rewrite the call as "
    "`curl -sL " + PROXY + "<same path>` with Bash (Nick's signed-in "
    "proxy), and follow the limits in .claude/agents/researcher.md "
    "('Consumer Reports: through Nick's proxy only'): a few pages per "
    "question, save HTML only in the scratchpad. The proxy answers only on "
    "Nick's tailnet. If it does not answer, do not read CR at all: record "
    "'not read: proxy unavailable' and go on."
)
NO_BOT_MESSAGE = (
    "Blocked: {site} must not be read with any automated tool. Its terms "
    "forbid it. Report it as 'not read' "
    "(.claude/agents/researcher.md, 'Sites you must not read with any "
    "automated tool')."
)

# Matching is on whole host names, so the proxy host
# (consumer-reports.*.ts.net) never matches.
_HOST = (
    r"(?:[a-z0-9-]+\.)*"
    r"(?:consumerreports\.org|reddit\.com|amazon(?:\.[a-z]{2,3}){1,2})"
)
SCHEME_URL_RE = re.compile(
    r"[a-z][a-z0-9+.-]*://(?:[^/\s'\"@]*@)?([^/\s'\"?#:]+)", re.I
)
BARE_HOST_RE = re.compile(r"(?<![\w.@/-])(" + _HOST + r")(?![\w-])", re.I)
# Programs that fetch a URL given on their command line. Only a segment
# whose command word is one of these is checked, so grep, git commit or
# gh pr create with a cited URL in its text stays allowed.
FETCHERS = {"curl", "wget", "xh", "http", "https", "aria2c", "lynx", "w3m"}
# Words that may come before the real command word.
PREFIXES = {"sudo", "xargs", "time", "command", "env", "nice", "nohup"}
# Interpreters, checked only when the segment also uses a fetch library.
INTERPRETERS = re.compile(r"^(python[0-9.]*|node|ruby|perl)$")
FETCH_LIB_RE = re.compile(r"urllib|requests|httpx|urlopen|fetch\(|LWP|open-uri")
SITE_QUERY_RE = re.compile(r"site:\s*(" + _HOST + r")(?![\w-])", re.I)
# A search that scrapes its results reads them; block one aimed at these.
SEARCH_TOPIC_RE = re.compile(r"\b(reddit|amazon|consumer\s*reports)\b", re.I)


def classify(host: str) -> str | None:
    """Return 'cr', 'nobot' or None for a bare host name."""
    host = host.lower().rstrip(".")
    if host == "consumerreports.org" or host.endswith(".consumerreports.org"):
        return "cr"
    if host in {"reddit.com", "redd.it", "amzn.to", "amzn.com"} or host.endswith(
        (".reddit.com", ".redd.it")
    ):
        return "nobot"
    # AWS documentation and consoles are not the shop.
    if host == "aws.amazon.com" or host.endswith(".aws.amazon.com"):
        return None
    labels = host.split(".")
    # amazon.com, www.amazon.co.uk, smile.amazon.de: label "amazon" just
    # before the TLD (or the two-part TLD).
    if "amazon" in labels[-3:-1]:
        return "nobot"
    return None


def message_for(kind: str, host: str) -> str:
    if kind == "cr":
        return CR_MESSAGE
    return NO_BOT_MESSAGE.format(site=host)


def check_url(url: str) -> str | None:
    host = urlparse(url if "://" in url else "//" + url).hostname or ""
    kind = classify(host)
    return message_for(kind, host) if kind else None


def command_word(segment: str) -> str:
    """The program a shell segment runs, skipping env vars and prefixes."""
    for word in segment.split():
        word = word.strip("'\"(")
        if not word or "=" in word.split("/")[-1] and not word.startswith("-"):
            continue  # VAR=value
        name = word.split("/")[-1]
        if name in PREFIXES or word.startswith("-"):
            continue
        return name
    return ""


def check_bash(command: str) -> str | None:
    hosts: list[str] = []
    segments = re.split(r"[|;&\n`]|\$\(", command)
    words = [command_word(s) for s in segments]
    # Inline interpreter code (python -c "...; urlopen(...)") spans the
    # separators above, so check the whole command in that case.
    if any(INTERPRETERS.match(w) for w in words) and FETCH_LIB_RE.search(command):
        hosts += SCHEME_URL_RE.findall(command)
    for segment, word in zip(segments, words, strict=True):
        if word not in FETCHERS:
            continue
        hosts += SCHEME_URL_RE.findall(segment)
        # Also catch `curl www.reddit.com/x` with no scheme.
        hosts += BARE_HOST_RE.findall(segment)
    for host in hosts:
        kind = classify(host)
        if kind:
            return message_for(kind, host)
    return None


def check(tool: str, tool_input: dict) -> str | None:
    if tool in URL_TOOLS:
        return check_url(str(tool_input.get("url", "")))
    if tool == SEARCH_TOOL:
        # A plain search returns snippets and stays allowed. A search that
        # also scrapes pages reads them, so block site: queries for these.
        if tool_input.get("scrapeOptions"):
            query = str(tool_input.get("query", ""))
            match = SITE_QUERY_RE.search(query)
            if match:
                host = match.group(1)
                return message_for(classify(host) or "nobot", host)
            topic = SEARCH_TOPIC_RE.search(query)
            if topic:
                word = topic.group(1).lower()
                if word.startswith("consumer"):
                    return CR_MESSAGE
                return NO_BOT_MESSAGE.format(site=word)
        return None
    if tool == "Bash":
        return check_bash(str(tool_input.get("command", "")))
    return None


def main() -> int:
    try:
        data = json.load(sys.stdin)
        tool = data.get("tool_name", "")
        tool_input = data.get("tool_input") or {}
        if not isinstance(tool, str) or not isinstance(tool_input, dict):
            return 0
        reason = check(tool, tool_input)
    except Exception:  # noqa: BLE001 - fail open on anything unexpected
        return 0
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
