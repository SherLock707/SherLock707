"""Profile data for the generators: GraphQL with a token (the Action), the public pages without one (local runs)."""
import json
import os
import re
import urllib.request
from datetime import date

USER = "SherLock707"
API = "https://api.github.com"


def get(url, body=None):
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    headers = {"User-Agent": "profile-generator", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        raw = r.read().decode()
    return raw if url.endswith("/contributions") else json.loads(raw)


def share(per_repo):
    """Each repo counts once, split by its own language sizes, so a theme-heavy dotfiles repo doesn't drown the rest."""
    out = {}
    for sizes in per_repo:
        total = sum(sizes.values())
        for name, size in sizes.items():
            out[name] = out.get(name, 0) + size / total
    return out


QUERY = """query($login: String!) {
  user(login: $login) {
    name createdAt followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes { name stargazerCount languages(first: 8, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } }
  }
}"""


def from_graphql():
    u = get(f"{API}/graphql", {"query": QUERY, "variables": {"login": USER}})["data"]["user"]
    repos = u["repositories"]["nodes"]
    langs = share({e["node"]["name"]: e["size"] for e in r["languages"]["edges"]} for r in repos)
    days = [(d["date"], d["contributionCount"]) for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]
    return {"name": u["name"], "created": u["createdAt"][:10], "followers": u["followers"]["totalCount"],
            "repos": u["repositories"]["totalCount"], "stars": sum(r["stargazerCount"] for r in repos),
            "languages": langs, "days": days}


def from_public():
    u = get(f"{API}/users/{USER}")
    repos = [r for r in get(f"{API}/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
    langs = share(get(r["languages_url"]) for r in repos)
    html = get(f"https://github.com/users/{USER}/contributions")
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>', html))
    days = []
    for day, cell in re.findall(r'<td[^>]*?data-date="([^"]+)"[^>]*?id="([^"]+)"', html):
        m = re.match(r"(\d+) contribution", tips.get(cell, ""))
        days.append((day, int(m.group(1)) if m else 0))
    days.sort()
    return {"name": u["name"], "created": u["created_at"][:10], "followers": u["followers"], "repos": len(repos),
            "stars": sum(r["stargazers_count"] for r in repos), "languages": langs, "days": days}


def load():
    d = from_graphql() if (os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")) else from_public()
    d["login"] = USER
    d["today"] = date.today().isoformat()
    return d
