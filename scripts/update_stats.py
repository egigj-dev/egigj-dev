"""Refresh the live stats block in README.md (run daily by GitHub Actions).

Fetches public GitHub data for GH_USER through the GraphQL API and rewrites the
text between the STATS markers in README.md as a small terminal-style block
with a monthly contribution sparkline.

Variables:
  USER      - GitHub login whose stats are shown (env GH_USER)
  TOKEN     - GitHub token used for the GraphQL API (env GH_TOKEN)
  README    - path to README.md
  START/END - markers delimiting the generated block inside README.md
  BARS      - sparkline characters from lowest to highest activity
"""
import json
import os
import re
import urllib.request
from collections import OrderedDict
from pathlib import Path

USER = os.environ.get("GH_USER", "egigj-dev")
TOKEN = os.environ.get("GH_TOKEN", "")
README = Path(__file__).resolve().parent.parent / "README.md"
START, END = "<!-- stats:start -->", "<!-- stats:end -->"
BARS = "▁▂▃▄▅▆▇█"

QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}"""


def fetch():
    """Return (days, public_repos); days is a list of (YYYY-MM-DD, count)."""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json"},
    )
    user = json.load(urllib.request.urlopen(req))["data"]["user"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    return days, user["repositories"]["totalCount"]


def render(days, repos):
    """Build the markdown stats block from daily counts and the repo count."""
    months = OrderedDict()
    for date, n in days:
        months[date[:7]] = months.get(date[:7], 0) + n
    last = list(months.items())[-12:]
    top = max(n for _, n in last) or 1
    # sqrt scaling keeps quiet months visible next to a single busy month
    spark = "".join(BARS[0] if n == 0 else BARS[1 + round((n / top) ** 0.5 * (len(BARS) - 2))] for _, n in last)
    spark2 = "".join(c * 2 for c in spark)
    labels = "".join("JFMAMJJASOND"[int(m[5:7]) - 1] + " " for m, _ in last)
    total = sum(n for _, n in days[-365:])
    active = sum(1 for _, n in days[-365:] if n)
    busiest = max(last, key=lambda kv: kv[1])[0]
    lines = [
        f"$ ./stats {USER}",
        f"contributions   {total} in the last 12 months, on {active} days",
        f"activity        {spark2}",
        f"                {labels.rstrip()}",
        f"busiest month   {busiest}",
        f"public repos    {repos}",
    ]
    return "```text\n" + "\n".join(lines) + "\n```"


def update(block):
    """Replace the text between the markers in README.md; return True if changed."""
    text = README.read_text()
    new = re.sub(f"{re.escape(START)}.*?{re.escape(END)}",
                 f"{START}\n{block}\n{END}", text, flags=re.S)
    if new != text:
        README.write_text(new)
    return new != text


if __name__ == "__main__":
    print("updated" if update(render(*fetch())) else "no change")
