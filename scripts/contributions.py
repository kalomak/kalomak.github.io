"""Update `contribution` items in content.json from merged GitHub PRs.

One item per external repo with at least MIN_STARS stars. Repos that already
have a non-contribution item are skipped. Existing contribution items keep
their priority and tags. Description is always the titles of the DESC_PRS
latest PRs. Items for repos not found by the search are left untouched.
Requires an authenticated `gh` CLI.

Usage: python3 scripts/contributions.py
"""

import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

USER = "kalomak"
MIN_STARS = 10
DESC_PRS = 3
CONTENT = Path(__file__).parent.parent / "content.json"


def gh(*args):
    return json.loads(subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout)


def merged_prs():
    """Map `owner/repo` to its merged PRs, sorted by number."""
    prs = gh("search", "prs", "--author", USER, "--merged", "--limit", "1000", "--json", "repository,number,title,url,closedAt")
    by_repo = defaultdict(list)
    for pr in prs:
        repo = pr["repository"]["nameWithOwner"]
        if not repo.startswith(f"{USER}/"):
            by_repo[repo].append(pr)
    return {repo: sorted(p, key=lambda pr: pr["number"]) for repo, p in by_repo.items()}


def repo_of(item):
    match = re.search(r"github\.com/([^/]+/[^/]+)", item["url"])
    return match and match[1]


def make_item(repo, prs, info, old):
    """Build the item for `repo`. Keeps hand-edited fields of `old`."""
    owner, name = repo.split("/")
    n = len(prs)
    new = {
        "title": name,
        "url": prs[0]["url"] if n == 1 else f"https://github.com/{repo}/pulls?q=is:pr+author:{USER}+is:merged",
        "subtitle": f"{owner} · {n} merged PR{'s' * (n > 1)}",
        "date": max(pr["closedAt"] for pr in prs)[:10],
        "priority": 100,
        "description": [pr["title"] for pr in sorted(prs, key=lambda pr: pr["closedAt"], reverse=True)[:DESC_PRS]],
        "links": {f"PR #{pr['number']}": pr["url"] for pr in prs},
        "tags": ["contribution", (info["language"] or "").lower()],
    }
    keep = {k: old[k] for k in ("priority", "tags") if k in old}
    return {**old, **new, **keep}


def main():
    content = json.loads(CONTENT.read_text())
    items = content["items"]
    existing = {repo_of(it): i for i, it in enumerate(items)}
    for repo, prs in merged_prs().items():
        info = gh("api", f"repos/{repo}")
        if info["stargazers_count"] < MIN_STARS:
            continue
        if repo not in existing:
            items.append(make_item(repo, prs, info, {}))
        elif "contribution" in items[existing[repo]]["tags"]:
            items[existing[repo]] = make_item(repo, prs, info, items[existing[repo]])
        else:
            print(f"{repo}: skipped, listed as non-contribution item")
            continue
        print(f"{repo}: {len(prs)} PRs")
    CONTENT.write_text(json.dumps(content, indent=4, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
