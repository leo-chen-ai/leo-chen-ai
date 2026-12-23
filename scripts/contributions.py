"""Update the merged PR count and highlight popular upstream projects."""

import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

README = Path(__file__).resolve().parents[1] / "README.md"
ACCOUNT = "leo-chen-ai"
TEAM_ORGS = ("corpdock-ai", "felo-inc", "sparticleinc")
MIN_STARS = 5_000
MAX_PROJECTS = 5
START = "<!-- contributions:start -->"
END = "<!-- contributions:end -->"
QUERY = """
query($login: String!, $endCursor: String) {
  user(login: $login) {
    pullRequests(first: 100, states: MERGED, after: $endCursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      totalCount
      pageInfo {hasNextPage endCursor}
      nodes {
        id number mergedAt
        mergedBy {login __typename}
        repository {id visibility nameWithOwner stargazerCount owner {login}}
      }
    }
  }
}
"""


def collect(pages):
    seen = set()
    projects = {}
    for page in pages:
        if page.get("errors"):
            raise ValueError("Incomplete response from GitHub")
        connection = page["data"]["user"]["pullRequests"]
        for pr in connection["nodes"]:
            if pr["id"] in seen:
                raise ValueError("Repeated PR across pages")
            seen.add(pr["id"])
            repo = pr["repository"]
            if not repo or repo["visibility"] != "PUBLIC":
                continue
            if repo["owner"]["login"].lower() in (ACCOUNT, *TEAM_ORGS):
                continue
            actor = pr["mergedBy"]
            if (
                not pr["mergedAt"]
                or not actor
                or actor["__typename"] != "User"
                or actor["login"].lower() == ACCOUNT
            ):
                continue
            name = repo["nameWithOwner"]
            if not re.fullmatch(r"[\w.-]+/[\w.-]+", name):
                raise ValueError("Unexpected repository name")
            project = projects.setdefault(
                repo["id"], {"name": name, "stars": repo["stargazerCount"], "prs": []}
            )
            project["prs"].append((pr["mergedAt"], int(pr["number"])))
    if (
        not pages
        or connection["pageInfo"]["hasNextPage"]
        or len(seen) != connection["totalCount"]
        or not projects
    ):
        raise ValueError("Incomplete results, keeping the previous README")
    return sorted(projects.values(), key=lambda p: (-p["stars"], p["name"].lower()))


def section(projects):
    total = sum(len(project["prs"]) for project in projects)
    filters = [
        f"author:{ACCOUNT}",
        "is:pr",
        "is:public",
        "is:merged",
        f"-user:{ACCOUNT}",
    ]
    filters.extend(f"-org:{org}" for org in TEAM_ORGS)
    url = "https://github.com/search?type=pullrequests&q=" + quote_plus(
        " ".join(filters)
    )
    heading = f"### Open Source Contributions · [{total} merged PR{'s' if total != 1 else ''}]({url})"
    highlights = [p for p in projects if p["stars"] >= MIN_STARS][:MAX_PROJECTS]
    if not highlights:
        return heading
    lines = [
        heading,
        "",
        "| Selected projects | Stars | Merged PRs |",
        "| --- | ---: | --- |",
    ]
    for project in highlights:
        repo = project["name"]
        base = f"https://github.com/{repo}"
        prs = sorted(project["prs"], reverse=True)
        links = [f"[#{n}]({base}/pull/{n})" for _, n in prs[:3]]
        if len(prs) > 3:
            query = quote_plus(f"is:pr is:merged author:{ACCOUNT}")
            links.append(f"[+{len(prs) - 3}]({base}/pulls?q={query})")
        lines.append(
            f"| [{repo}]({base}) | ⭐ {project['stars']:,} | {' · '.join(links)} |"
        )
    return "\n".join(lines)


def update(markdown, content):
    if markdown.count(START) != 1 or markdown.count(END) != 1:
        raise ValueError("Expected a single contributions section")
    prefix, rest = markdown.split(START)
    _, suffix = rest.split(END)
    return f"{prefix}{START}\n\n{content}\n\n{END}{suffix}"


if __name__ == "__main__":
    payload = subprocess.check_output(
        [
            "gh",
            "api",
            "graphql",
            "--paginate",
            "--slurp",
            "-f",
            f"login={ACCOUNT}",
            "-f",
            f"query={QUERY}",
        ]
    )
    content = section(collect(json.loads(payload)))
    README.write_text(update(README.read_text(), content))
    print(content)
