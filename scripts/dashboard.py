"""Build assets/dashboard.svg from public GitHub data.

Run daily by .github/workflows/dashboard.yml with the workflow's own token.
Only public repositories are read, and the profile repository itself is left
out so the bot's daily commit never shows up as "last pushed".

    GITHUB_TOKEN=... python scripts/dashboard.py
    python scripts/dashboard.py --demo      (made-up numbers, for previews)
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request

from sigil import MONO, anim, svg, text

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGIN = os.environ.get("LOGIN", "Eustakius")
DAYS = 90

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes { name pushedAt }
    }
  }
}
"""


def fetch():
    token = os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    user = payload["data"]["user"]

    days = [(d["date"], d["contributionCount"])
            for week in user["contributionsCollection"]["contributionCalendar"]["weeks"]
            for d in week["contributionDays"]]
    repos = [r for r in user["repositories"]["nodes"] if r["name"].lower() != LOGIN.lower()]
    last = repos[0] if repos else None
    return {"days": days, "last": (last["name"], last["pushedAt"][:10]) if last else ("-", "-")}


def demo():
    rng = random.Random(7)
    today = dt.date.today()
    days = [((today - dt.timedelta(days=i)).isoformat(), rng.choice([0, 0, 1, 2, 3, 5, 8, 13]))
            for i in range(120)][::-1]
    return {"days": days, "last": ("equalizer-apo-editor", today.isoformat())}


def build(data) -> str:
    """One line of needles, one per day, and two plain sentences."""
    W, H = 1200, 230
    days = data["days"][-DAYS:]
    parts = [f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="#000" stroke="#27272a"/>']
    left, right, base, tallest = 36, W - 36, 168, 104
    peak = max([c for _, c in days] + [1])
    step = (right - left) / len(days)
    parts.append(f'<line x1="{left}" y1="{base}" x2="{right}" y2="{base}" stroke="#ececec" stroke-opacity=".7"/>')
    for i, (date, count) in enumerate(days):
        if count == 0:
            continue
        cx = left + step * (i + 0.5)
        h = 10 + (tallest - 10) * count / peak
        lean = 3 if i % 2 else -3
        d = (f"M{cx - 1.6:.1f},{base} Q{cx - 0.4:.1f},{base - h * 0.6:.1f} {cx + lean:.1f},{base - h:.1f} "
             f"Q{cx + 0.4:.1f},{base - h * 0.6:.1f} {cx + 1.6:.1f},{base}Z")
        parts.append(f'<path d="{d}" fill="#ececec">{anim("opacity", 0, 1, 0.2 + i * 0.02, 0.3, "0 0 1 1")}'
                     f"<title>{date}: {count}</title></path>")
    total = sum(c for _, c in days)
    name, date = data["last"]
    parts.append(text(36, 204, f"{total} public contributions in the last {DAYS} days. "
                               f"Last pushed: {name}, {date}.", 13, "#a1a1aa", MONO))
    parts.append(text(W - 36, 204, f"updated {dt.date.today().isoformat()}", 11, "#52525b", MONO, anchor="end"))
    return svg(W, H, "".join(parts), "Public GitHub activity")


def main():
    data = demo() if "--demo" in sys.argv else fetch()
    path = os.path.join(ROOT, "assets", "dashboard.svg")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build(data))
    print("wrote", path)


if __name__ == "__main__":
    main()
