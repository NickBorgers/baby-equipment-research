"""The PreToolUse hook must block forbidden sites and allow everything else."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = (
    Path(__file__).resolve().parent.parent
    / ".claude"
    / "hooks"
    / "block-forbidden-sites.py"
)
PROXY = "https://consumer-reports.featherback-mermaid.ts.net/babies-kids/car-seats/"


def run(stdin: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(HOOK)], input=stdin, capture_output=True, text=True
    )


def call(tool: str, **tool_input) -> subprocess.CompletedProcess:
    return run(json.dumps({"tool_name": tool, "tool_input": tool_input}))


def bash(command: str) -> subprocess.CompletedProcess:
    return call("Bash", command=command)


@pytest.mark.parametrize(
    "tool",
    [
        "mcp__firecrawl__firecrawl_scrape",
        "mcp__firecrawl__firecrawl_map",
        "WebFetch",
    ],
)
def test_cr_blocked_with_proxy_hint(tool):
    result = call(tool, url="https://www.consumerreports.org/babies-kids/car-seats/")
    assert result.returncode == 2
    assert "consumer-reports.featherback-mermaid.ts.net" in result.stderr
    # Friends' clones cannot reach the proxy; the message says what to do.
    assert "not read: proxy unavailable" in result.stderr


def test_blocking_needs_no_network_or_tailnet():
    """The rules are string matches. A bare env with dead proxies still blocks."""
    env = {"PATH": "/usr/bin:/bin", "HTTPS_PROXY": "http://127.0.0.1:9"}
    result = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(
            {"tool_name": "WebFetch", "tool_input": {"url": "https://www.reddit.com/r/x"}}
        ),
        capture_output=True,
        text=True,
        env=env,
    )
    assert result.returncode == 2


def test_cr_proxy_curl_allowed():
    assert bash(f"curl -sL {PROXY}").returncode == 0


@pytest.mark.parametrize(
    "command",
    [
        "curl -sL https://www.consumerreports.org/babies-kids/car-seats/",
        "curl -sL consumerreports.org/x | head",
        "wget -qO- 'https://reddit.com/r/baby'",
        "curl https://www.amazon.com/dp/B000",
        "curl https://www.amazon.co.uk/dp/B000",
        "sudo curl https://www.consumerreports.org/x",
        "FOO=1 wget https://redd.it/abc",
        "echo hi && curl -s https://amzn.to/xyz",
        "x=$(curl -s https://www.reddit.com/r/baby)",
        "python3 -c \"import urllib.request as u; u.urlopen('https://www.reddit.com/')\"",
    ],
)
def test_bash_forbidden_urls_blocked(command):
    assert bash(command).returncode == 2


CR_URL = "https://www.consumerreports.org/babies-kids/strollers/uppababy-minu-v3/m418632/"


@pytest.mark.parametrize(
    "command",
    [
        f'grep -n "{CR_URL}" candidates/items/stroller.yaml',
        'grep -rn "http.*consumerreports.org" research/',
        f'git commit -m "Cite CR ({CR_URL})"',
        f'gh pr create --title t --body "see {CR_URL}"',
        'grep -rn "reddit.com links" research/',
        "curl -s https://docs.aws.amazon.com/s3/",
        "python3 -I tools/candidates.py --check",
    ],
)
def test_bash_mentions_without_fetching_allowed(command):
    assert bash(command).returncode == 0


def test_search_with_scrape_on_forbidden_topic_blocked():
    result = call(
        "mcp__firecrawl__firecrawl_search",
        query="uppababy minu v3 reddit",
        scrapeOptions={"formats": ["markdown"]},
    )
    assert result.returncode == 2


@pytest.mark.parametrize(
    "url", ["https://old.reddit.com/r/x", "https://www.amazon.com/dp/B000"]
)
def test_reddit_amazon_webfetch_blocked(url):
    result = call("WebFetch", url=url, prompt="read")
    assert result.returncode == 2
    assert "automated" in result.stderr


def test_search_with_scrape_on_forbidden_site_blocked():
    result = call(
        "mcp__firecrawl__firecrawl_search",
        query="site:consumerreports.org uppababy aria",
        scrapeOptions={"formats": ["markdown"]},
    )
    assert result.returncode == 2


def test_plain_search_allowed():
    result = call(
        "mcp__firecrawl__firecrawl_search", query="site:consumerreports.org aria"
    )
    assert result.returncode == 0


@pytest.mark.parametrize(
    ("tool", "tool_input"),
    [
        ("mcp__firecrawl__firecrawl_scrape", {"url": "https://babygearlab.com/x"}),
        ("WebFetch", {"url": "https://www.nhtsa.gov/"}),
        ("Bash", {"command": "grep amazon.com research/notes/x.md"}),
        ("Bash", {"command": "make check"}),
    ],
)
def test_other_calls_allowed(tool, tool_input):
    assert call(tool, **tool_input).returncode == 0


@pytest.mark.parametrize(
    "stdin", ["", "not json", "[]", '{"tool_name": 5}', '{"tool_input": 1}']
)
def test_malformed_input_fails_open(stdin):
    assert run(stdin).returncode == 0
