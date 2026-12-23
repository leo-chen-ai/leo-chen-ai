"""Update the merged PR count and highlight popular upstream projects."""

import hashlib
import json
import re
import subprocess
from html import escape
from pathlib import Path
from urllib.parse import quote_plus

from profile_art import ASSETS, Panel, avatar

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
        id number mergedAt title
        mergedBy {login __typename}
        repository {id visibility nameWithOwner stargazerCount owner {login avatarUrl(size: 100)}}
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
                repo["id"],
                {
                    "name": name,
                    "stars": repo["stargazerCount"],
                    "prs": [],
                    "avatar_url": repo["owner"]["avatarUrl"],
                    "titles": {},
                },
            )
            project["titles"][int(pr["number"])] = pr["title"]
            project["prs"].append((pr["mergedAt"], int(pr["number"])))
    if (
        not pages
        or connection["pageInfo"]["hasNextPage"]
        or len(seen) != connection["totalCount"]
        or not projects
    ):
        raise ValueError("Incomplete results, keeping the previous README")
    return sorted(projects.values(), key=lambda p: (-p["stars"], p["name"].lower()))


def render(projects, output=ASSETS):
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
    assets = {}
    links = []

    def panel(slug, href, alt, draw):
        variants = {}
        for compact in (False, True):
            for dark in (False, True):
                key = f"{'mobile-' if compact else ''}{'dark' if dark else 'light'}.svg"
                variants[key] = draw(Panel(compact, dark))

        # GitHub caches raw images independently of the profile README.
        version = hashlib.sha256("".join(variants.values()).encode()).hexdigest()[:12]
        slug = f"{slug}-{version}"
        for key, svg in variants.items():
            assets[f"{slug}-{key}"] = svg
        src = f"./assets/merged/{slug}"
        links.append(f'''<a href="{escape(href)}"><picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{src}-mobile-dark.svg">
  <source media="(max-width: 600px)" srcset="{src}-mobile-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="{src}-dark.svg">
  <img src="{src}-light.svg" width="100%" alt="{escape(alt)}">
</picture></a>''')

    panel(
        "summary",
        url,
        f"{total} merged PRs across {len(projects)} repositories",
        lambda card: card.summary(total, len(projects)),
    )
    highlights = [p for p in projects if p["stars"] >= MIN_STARS][:MAX_PROJECTS]
    for project in highlights:
        repo = project["name"]
        prs = project["prs"]
        base = f"https://github.com/{repo}"
        if len(prs) == 1:
            link = f"{base}/pull/{prs[0][1]}"
        else:
            link = base + "/pulls?q=" + quote_plus(f"is:pr is:merged author:{ACCOUNT}")
        photo = avatar(project["avatar_url"])
        alt = f"{repo} · {project['stars']:,} stars · {len(prs)} merged PR{'s' if len(prs) != 1 else ''}"
        panel(
            repo.replace("/", "--"),
            link,
            alt,
            lambda card, p=project, image=photo: card.project(p, image),
        )

    output.mkdir(exist_ok=True, parents=True)
    for key, svg in assets.items():
        (output / key).write_text(svg)
    for old in output.glob("*.svg"):
        if old.name not in assets:
            old.unlink()
    return '<p align="center">\n' + "<br>\n".join(links) + "\n</p>"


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
    content = render(collect(json.loads(payload)))
    README.write_text(update(README.read_text(), content))
    print(content)
