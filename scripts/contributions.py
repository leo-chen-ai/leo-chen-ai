"""Refresh the public community contribution card from GitHub's PR records."""

import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ACCOUNT = "leo-chen-ai"
EXCLUDED = {ACCOUNT, "corpdock-ai", "felo-inc", "sparticleinc"}
QUERY = """
query($login: String!, $endCursor: String) {
  user(login: $login) {
    pullRequests(first: 100, after: $endCursor, orderBy: {field: CREATED_AT, direction: ASC}) {
      totalCount
      pageInfo {hasNextPage endCursor}
      nodes {
        id state mergedAt
        mergedBy {login __typename}
        repository {id visibility owner {login}}
      }
    }
  }
}
"""


def counts(pages):
    seen, projects, accepted = set(), set(), set()
    merged = submitted = 0
    for page in pages:
        if page.get("errors"):
            raise ValueError("Incomplete GitHub response")
        connection = page["data"]["user"]["pullRequests"]
        for pr in connection["nodes"]:
            if pr["id"] in seen:
                raise ValueError("Duplicate PR across pages")
            seen.add(pr["id"])
            repo = pr["repository"]
            if not repo or repo["visibility"] != "PUBLIC":
                continue
            if repo["owner"]["login"].lower() in EXCLUDED:
                continue
            submitted += 1
            projects.add(repo["id"])
            actor = pr["mergedBy"]
            if (
                pr["state"] == "MERGED"
                and pr["mergedAt"]
                and actor
                and actor["__typename"] == "User"
                and actor["login"].lower() != ACCOUNT
            ):
                merged += 1
                accepted.add(repo["id"])
    if (
        not pages
        or connection["pageInfo"]["hasNextPage"]
        or len(seen) != connection["totalCount"]
    ):
        raise ValueError("Missing PRs, keeping the previous card")
    if not submitted:
        raise ValueError("No public contributions returned")
    return merged, len(accepted), len(projects), submitted


def replace_one(text, pattern, value):
    result, n = re.subn(pattern, lambda _: value, text, flags=re.MULTILINE)
    if n != 1:
        raise ValueError(f"Expected one match for {pattern}, got {n}")
    return result


def refresh(stats):
    merged, accepted, projects, submitted = stats
    description = (
        f"{merged} 个 PR 由其他维护者合并，已被 {accepted} 个项目采纳。"
        f"共向 {projects} 个开源项目提交 {submitted} 个 PR。"
    )
    asset = ROOT / "assets/contributions.svg"
    readme = ROOT / "README.md"
    svg = replace_one(
        asset.read_text(),
        r'<title id="title">[^<]*</title>',
        f'<title id="title">{description}</title>',
    )
    for name, value in (
        ("merged", merged),
        ("projects", projects),
        ("submitted", submitted),
    ):
        svg = replace_one(
            svg, rf'id="{name}">[0-9]+</text>', f'id="{name}">{value}</text>'
        )
    md = replace_one(
        readme.read_text(),
        r"^!\[[^\]]*\]\(\./assets/contributions\.svg\)$",
        f"![{description}](./assets/contributions.svg)",
    )
    asset.write_text(svg)
    readme.write_text(md)
    print(description)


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
    refresh(counts(json.loads(payload)))
