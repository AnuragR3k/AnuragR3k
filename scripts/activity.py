"""Draws media/stats.svg and media/contributions.svg from the GitHub API. Needs GITHUB_TOKEN."""
import json
import os
import urllib.request
from datetime import date
from pathlib import Path

OUT = Path(__file__).parent.parent / "media"
LOGIN = "AnuragR3k"
FONT = "Verdana,Geneva,DejaVu Sans,sans-serif"
SHADES = {"NONE": "#1b1b1b", "FIRST_QUARTILE": "#5a5a5a", "SECOND_QUARTILE": "#8c8c8c",
          "THIRD_QUARTILE": "#c0c0c0", "FOURTH_QUARTILE": "#f2f1ed"}
QUERY = """query($login:String!){user(login:$login){
  followers{totalCount}
  repositories(first:100,ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false){nodes{stargazerCount}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""

request = urllib.request.Request(
    "https://api.github.com/graphql",
    json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
    {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
)
with urllib.request.urlopen(request) as r:
    reply = json.load(r)
if reply.get("errors"):
    raise SystemExit(reply["errors"])
user = reply["data"]["user"]
calendar = user["contributionsCollection"]["contributionCalendar"]


def text(x, y, value, size=10, fill="#fff", extra=""):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" fill="{fill}" {extra}>{value}</text>'


stats = [("STARS", sum(n["stargazerCount"] for n in user["repositories"]["nodes"])),
         ("CONTRIBUTIONS", calendar["totalContributions"]),
         ("FOLLOWERS", user["followers"]["totalCount"])]
x, parts = 0, []
for label, value in stats:
    a, b = round(len(label) * 8.6), round(len(str(value)) * 8.6)
    w = a + b + 38
    parts.append(f'<rect x="{x}" width="{w}" height="26" fill="#000"/>'
                 + text(x + 12, 17, label, fill="#b5b5b5", extra=f'textLength="{a}"')
                 + text(x + a + 26, 17, value, extra=f'font-weight="700" textLength="{b}"'))
    x += w + 6
summary = ", ".join(f"{v} {k.lower()}" for k, v in stats)
(OUT / "stats.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{x - 6}" height="26" role="img" aria-label="{summary}">{"".join(parts)}</svg>\n')

weeks, step, left, top = calendar["weeks"], 15, 44, 34
parts, last_label = [], -9
for i, week in enumerate(weeks):
    for day in week["contributionDays"]:
        parts.append(f'<rect x="{left + i * step}" y="{top + day["weekday"] * step}" width="12" height="12" rx="2" '
                     f'fill="{SHADES[day["contributionLevel"]]}"><title>{day["date"]}: {day["contributionCount"]}</title></rect>')
        when = date.fromisoformat(day["date"])
        if when.day == 1 and i - last_label > 2 and i < len(weeks) - 2:
            parts.append(text(left + i * step, 22, when.strftime("%b"), fill="#b5b5b5"))
            last_label = i
for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
    parts.append(text(12, top + row * step + 10, name, 9, "#b5b5b5"))
w, h = left + len(weeks) * step + 10, top + 7 * step + 10
(OUT / "contributions.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
    f'aria-label="{calendar["totalContributions"]} contributions in the last year">'
    f'<rect width="100%" height="100%" fill="#000"/>{"".join(parts)}</svg>\n')
