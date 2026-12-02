"""DefCode GitHub integration plugin.

Read-only commands:
  github repo OWNER/REPO
  github issues OWNER/REPO [LIMIT]
  github commits OWNER/REPO [LIMIT]
  github file OWNER/REPO PATH
  github search QUERY

Set GITHUB_TOKEN (or GH_TOKEN) for private repositories and higher API limits.
This plugin only performs GET requests and does not create, edit, or delete GitHub data.
"""

from __future__ import annotations

import base64
import json
import os
import re
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

API_ROOT = "https://api.github.com"
USER_AGENT = "DefCode-GitHub-Plugin/1.0"


class GitHubPluginError(RuntimeError):
    pass


def _validate_repo(value: str) -> str:
    parts = value.split("/")
    valid_part = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9_.-]{0,98}[A-Za-z0-9])?")
    if len(parts) != 2 or any(not valid_part.fullmatch(part) for part in parts):
        raise GitHubPluginError("Repository must look like OWNER/REPO.")
    return value


def _request(path: str) -> object:
    if not path.startswith("/") or path.startswith("//") or ".." in path.split("/"):
        raise GitHubPluginError("Invalid GitHub API path.")
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": USER_AGENT,
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request(API_ROOT + path, headers=headers, method="GET")
    try:
        with urlopen(request, timeout=20) as response:
            payload = response.read(2_000_001)
    except HTTPError as exc:
        detail = exc.read(4000).decode("utf-8", errors="replace")
        if exc.code == 404:
            raise GitHubPluginError("Repository or resource not found, or the token cannot read it.") from exc
        if exc.code == 401:
            raise GitHubPluginError("GitHub rejected the token. Check GITHUB_TOKEN or GH_TOKEN.") from exc
        if exc.code == 403:
            raise GitHubPluginError("GitHub denied the request or the API rate limit was reached.") from exc
        raise GitHubPluginError(f"GitHub API HTTP {exc.code}: {detail}") from exc
    except (URLError, TimeoutError, OSError) as exc:
        raise GitHubPluginError(f"Could not connect to GitHub: {exc}") from exc
    if len(payload) > 2_000_000:
        raise GitHubPluginError("GitHub response exceeded the 2 MB safety limit.")
    try:
        return json.loads(payload.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise GitHubPluginError("GitHub returned invalid JSON.") from exc


def _limit(value: str | None) -> int:
    if not value:
        return 10
    try:
        parsed = int(value)
    except ValueError as exc:
        raise GitHubPluginError("Limit must be a number from 1 to 30.") from exc
    if not 1 <= parsed <= 30:
        raise GitHubPluginError("Limit must be from 1 to 30.")
    return parsed


def _repo(args: list[str]) -> None:
    if len(args) != 1:
        raise GitHubPluginError("Usage: github repo OWNER/REPO")
    full_name = _validate_repo(args[0])
    data = _request(f"/repos/{full_name}")
    if not isinstance(data, dict):
        raise GitHubPluginError("Unexpected repository response.")
    print(f"\n{data.get('full_name', full_name)}")
    print(f"  Description : {data.get('description') or '(no description)'}")
    print(f"  Visibility  : {'private' if data.get('private') else 'public'}")
    print(f"  Default     : {data.get('default_branch', 'unknown')}")
    print(f"  Stars       : {data.get('stargazers_count', 0)}")
    print(f"  Forks       : {data.get('forks_count', 0)}")
    print(f"  Open issues : {data.get('open_issues_count', 0)}")
    print(f"  URL         : {data.get('html_url', '')}")


def _issues(args: list[str]) -> None:
    if not 1 <= len(args) <= 2:
        raise GitHubPluginError("Usage: github issues OWNER/REPO [LIMIT]")
    repo = _validate_repo(args[0])
    amount = _limit(args[1] if len(args) == 2 else None)
    data = _request(f"/repos/{repo}/issues?{urlencode({'state': 'open', 'per_page': amount})}")
    if not isinstance(data, list):
        raise GitHubPluginError("Unexpected issues response.")
    issues = [item for item in data if isinstance(item, dict) and "pull_request" not in item]
    if not issues:
        print("No open issues found.")
        return
    print(f"\nOpen issues in {repo}:")
    for item in issues:
        print(f"  #{item.get('number')} {item.get('title')} [{item.get('user', {}).get('login', 'unknown')}]")
        print(f"     {item.get('html_url', '')}")


def _commits(args: list[str]) -> None:
    if not 1 <= len(args) <= 2:
        raise GitHubPluginError("Usage: github commits OWNER/REPO [LIMIT]")
    repo = _validate_repo(args[0])
    amount = _limit(args[1] if len(args) == 2 else None)
    data = _request(f"/repos/{repo}/commits?{urlencode({'per_page': amount})}")
    if not isinstance(data, list):
        raise GitHubPluginError("Unexpected commits response.")
    print(f"\nRecent commits in {repo}:")
    for item in data:
        if not isinstance(item, dict):
            continue
        commit = item.get("commit", {})
        message = str(commit.get("message", "")).splitlines()[0]
        print(f"  {str(item.get('sha', ''))[:8]}  {message}")


def _file(args: list[str]) -> None:
    if len(args) != 2:
        raise GitHubPluginError("Usage: github file OWNER/REPO PATH")
    repo = _validate_repo(args[0])
    path = args[1].strip("/")
    if not path or any(part in {"", ".", ".."} for part in path.split("/")):
        raise GitHubPluginError("File path must be relative to the repository root.")
    encoded_path = quote(path, safe="/")
    data = _request(f"/repos/{repo}/contents/{encoded_path}")
    if not isinstance(data, dict) or data.get("type") != "file":
        raise GitHubPluginError("The requested path is not a single file.")
    content = data.get("content", "")
    if data.get("encoding") != "base64" or not isinstance(content, str):
        raise GitHubPluginError("GitHub did not return base64 file content.")
    try:
        decoded = base64.b64decode(content, validate=False).decode("utf-8", errors="replace")
    except (ValueError, UnicodeError) as exc:
        raise GitHubPluginError("Could not decode the file content.") from exc
    print(f"\n--- {repo}/{path} ---")
    print(decoded[:20_000])
    if len(decoded) > 20_000:
        print("\n[output truncated at 20,000 characters]")


def _search(args: list[str]) -> None:
    if not args:
        raise GitHubPluginError("Usage: github search SEARCH TERMS")
    query = " ".join(args).strip()
    if not query or len(query) > 180:
        raise GitHubPluginError("Search query must contain 1–180 characters.")
    data = _request(f"/search/repositories?{urlencode({'q': query, 'per_page': 10})}")
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise GitHubPluginError("Unexpected repository search response.")
    items = data["items"]
    if not items:
        print("No repositories found.")
        return
    print(f"\nGitHub repository search: {query}")
    for item in items:
        if isinstance(item, dict):
            print(f"  {item.get('full_name')} — {item.get('description') or '(no description)'}")
            print(f"     {item.get('html_url', '')}")


def _show_help() -> None:
    print(
        """
DefCode GitHub plugin (read-only):
  github repo OWNER/REPO       Show repository details
  github issues OWNER/REPO     List open issues (default 10)
  github issues OWNER/REPO 20  List up to 30 open issues
  github commits OWNER/REPO    Show recent commits
  github file OWNER/REPO PATH  Read a text file from a repository
  github search QUERY          Search public repositories
  github help                  Show this help

Use GITHUB_TOKEN or GH_TOKEN for private repositories.
The plugin only reads GitHub data. It does not create or edit repositories,
issues, pull requests, comments, files, branches or releases.
"""
    )


def register(api):
    def github_command(args: list[str]) -> None:
        if not args or args[0].lower() == "help":
            _show_help()
            return
        command, rest = args[0].lower(), args[1:]
        actions = {
            "repo": _repo,
            "issues": _issues,
            "commits": _commits,
            "file": _file,
            "search": _search,
        }
        handler = actions.get(command)
        if handler is None:
            _show_help()
            return
        try:
            handler(rest)
        except GitHubPluginError as exc:
            print(f"GitHub plugin: {exc}")

    api.register_command(
        "github",
        github_command,
        description="Read GitHub repositories, issues, commits and files",
    )
