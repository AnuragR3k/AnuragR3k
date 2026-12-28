"""Draws the black badges in media/badges. Run by hand after changing the list: python3 scripts/badges.py"""
import re
import urllib.request
from html import escape
from pathlib import Path

OUT = Path(__file__).parent.parent / "media" / "badges"
ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@13.0.0/icons/{}.svg"
FONT = "Verdana,Geneva,DejaVu Sans,sans-serif"

# file name: (label, simple-icons name or None)
BADGES = {
    "seesby": ("Seesby", "npm"), "greywatch": ("greywatch", "linux"), "vulnx": ("vulnx", "python"),
    "mini-soar-triage": ("mini-soar-triage", "python"), "evalharness": ("evalharness", "python"),
    "python": ("Python", "python"), "java": ("Java", "openjdk"), "javascript": ("JavaScript", "javascript"),
    "typescript": ("TypeScript", "typescript"), "fastapi": ("FastAPI", "fastapi"),
    "spring-boot": ("Spring Boot", "springboot"), "react": ("React", "react"), "mysql": ("MySQL", "mysql"),
    "sqlite": ("SQLite", "sqlite"), "docker": ("Docker", "docker"), "aws": ("AWS", "amazonwebservices"),
    "github-actions": ("GitHub Actions", "githubactions"),
    "portfolio": ("Portfolio", "vercel"), "linkedin": ("LinkedIn", "linkedin"),
    "instagram": ("Instagram", "instagram"), "x": ("X", "x"), "email": ("Email", "gmail"),
}


def badge(label, icon):
    text = label.upper()
    width = round(len(text) * 8.6)
    path = ""
    if icon:
        with urllib.request.urlopen(ICONS.format(icon)) as r:
            path = re.search(r' d="([^"]+)"', r.read().decode()).group(1)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width + 42}" height="26" role="img" aria-label="{escape(label)}">'
        f'<rect width="100%" height="100%" fill="#000"/>'
        f'<path transform="translate(10 6.5) scale(.5417)" fill="#fff" d="{path}"/>'
        f'<text x="31" y="17" fill="#fff" font-family="{FONT}" font-size="10" font-weight="700" '
        f'textLength="{width}">{escape(text)}</text></svg>\n'
    )


OUT.mkdir(parents=True, exist_ok=True)
for name, (label, icon) in BADGES.items():
    (OUT / f"{name}.svg").write_text(badge(label, icon))
