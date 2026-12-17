"""Redraw the live contribution heatmap from real GitHub activity (run daily by GitHub Actions).

Variables:
  USER   - GitHub login whose activity is drawn (env GH_USER)
  TOKEN  - token for the GraphQL API (env GH_TOKEN; GITHUB_TOKEN in Actions)
  QUERY  - GraphQL query for the contribution calendar
"""
import json
import os
import urllib.request

from profile_svgs import build_live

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


if __name__ == "__main__":
    weeks = fetch_weeks()
    build_live(weeks)
    print("weeks", len(weeks), "total", sum(c for w in weeks for _, c in w))
