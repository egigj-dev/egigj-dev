"""Redraw the live assets: contribution heatmap and hero avatar (run daily by GitHub Actions).

Variables:
  USER   - GitHub login whose activity is drawn (env GH_USER)
  TOKEN  - token for the GraphQL API (env GH_TOKEN; GITHUB_TOKEN in Actions)
  QUERY  - GraphQL query for the contribution calendar
"""
import io
import json
import os
import urllib.request

from PIL import Image

from profile_svgs import PHOTO, build_live

USER = os.environ.get("GH_USER", "egigj-dev")
TOKEN = os.environ.get("GH_TOKEN", "")
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch_weeks():
    """Return the calendar as a list of weeks, each a list of (YYYY-MM-DD, count)."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    weeks = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [[(d["date"], d["contributionCount"]) for d in w["contributionDays"]] for w in weeks]


def fetch_avatar(size=336):
    """Save the GitHub avatar as a small JPEG, so the hero SVG that embeds it stays light."""
    with urllib.request.urlopen(f"https://github.com/{USER}.png?size={size}") as r:
        im = Image.open(io.BytesIO(r.read())).convert("RGB")
    im.thumbnail((size, size))
    im.save(PHOTO, format="JPEG", quality=85, optimize=True)


if __name__ == "__main__":
    fetch_avatar()
    weeks = fetch_weeks()
    build_live(weeks)
    print("weeks", len(weeks), "total", sum(c for w in weeks for _, c in w))
