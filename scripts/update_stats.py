"""Redraw the live profile SVGs from real GitHub activity (run daily by GitHub Actions).

Fetches the contribution calendar for GH_USER via the GraphQL API, sums it per month,
and rebuilds the hero chart and the terminal's activity line (profile_svgs.build_live).

Variables:
  USER   - GitHub login whose activity is drawn (env GH_USER)
  TOKEN  - token for the GraphQL API (env GH_TOKEN; GITHUB_TOKEN in Actions)
  QUERY  - GraphQL query for the contribution calendar
"""
import json
import os
import urllib.request
from collections import OrderedDict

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


def fetch_days():
    """Return [(YYYY-MM-DD, count), ...] for roughly the last year."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    weeks = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def summarise(days):
    """Return (monthly, total): last 12 months as (month letter, count), and the 365-day total."""
    months = OrderedDict()
    for date, n in days:
        months[date[:7]] = months.get(date[:7], 0) + n
    monthly = [("JFMAMJJASOND"[int(m[5:]) - 1], n) for m, n in list(months.items())[-12:]]
    return monthly, sum(n for _, n in days[-365:])


if __name__ == "__main__":
    monthly, total = summarise(fetch_days())
    build_live(monthly, total)
    print("total", total, monthly)
