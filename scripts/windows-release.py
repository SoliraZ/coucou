#!/usr/bin/env python3
"""A Windows release's page on GitHub: its banner and its description.

Both come from the version's CHANGELOG section ("## Windows 0.6.100 (…) — December 3, 2026"):
its date, its first paragraph, its bullets ("- **Title** — what it does") and an optional
"Fixes:" list.

    python3 scripts/windows-release.py banner 0.6.100
        Writes .github/release-banners/windows-0.6.100-dark.svg and -light.svg: the island,
        Mochi jumping into its ceiling, and the version's first three titles as pills.
        Commit them before pushing the tag: the description shows them from the repository.

    python3 scripts/windows-release.py notes 0.6.100 [git ref] > release-notes.md
        The release description. The banner is shown from the given ref (the tag by default).

The release workflow (.github/workflows/windows.yml) runs `notes`; it fails if the
CHANGELOG section or the banner is missing.
"""
import math
import os
import re
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
BANNERS = ROOT / ".github" / "release-banners"
REPO = os.environ.get("GITHUB_REPOSITORY", "SoliraZ/coucou")


# ── CHANGELOG ────────────────────────────────────────────────────────────────

def section(version):
    lines = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines()
    head = re.compile(rf"^## Windows( and Linux)? {re.escape(version)}( |$)")
    start = next((i for i, l in enumerate(lines) if head.match(l)), None)
    if start is None:
        sys.exit(f"CHANGELOG.md has no '## Windows {version}' section")
    body = []
    for l in lines[start + 1:]:
        if l.startswith("## "):
            break
        body.append(l)
    date = lines[start].split("—")[-1].strip() if "—" in lines[start] else ""

    intro, features, fixes, target = [], [], [], None
    for l in body:
        s = l.strip()
        if not s:
            continue
        if s.rstrip(":").lower() == "fixes":
            target = fixes
            continue
        if s.startswith("- "):
            target = target if target is fixes else features
            target.append(s[2:])
        elif target is None:
            intro.append(s)
    return date, " ".join(intro), [split_item(f) for f in features], [split_item(f) for f in fixes]


def split_item(item):
    """'**Title** *(Windows)* — text' → ('Title', 'text.')"""
    m = re.match(r"\*\*(.+?)\*\*(.*)", item)
    if not m:
        return None, sentence(item)
    title, rest = m.group(1), m.group(2)
    rest = re.sub(r"^\s*\*\([^)]*\)\*", "", rest)        # the *(Windows)* tag
    rest = re.sub(r"^\s*[—–-]\s*", "", rest).strip()
    return title, sentence(rest) if rest else ""


def sentence(text):
    text = text.strip()
    if text and text[0].islower():
        text = text[0].upper() + text[1:]
    return text if not text or text[-1] in ".!?)" else text + "."


# ── Banner ───────────────────────────────────────────────────────────────────

W, H = 1280, 380
SANS = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI Variable Display','Segoe UI',Inter,Roboto,sans-serif"
# The pills' colours of the island (teal, amber, purple): text, fill, border, mini Mochi.
PILLS = [
    ("#5FE0C0", "#123A33", "#2C7D6B", "#4FD1B0"),
    ("#F6C35A", "#3A2F17", "#7A6127", "#E9B347"),
    ("#B9A6FF", "#2A2540", "#5B4E8C", "#A895F2"),
]


def superellipse(rx, ry, n=72):
    pts = []
    for i in range(n):
        a = i / n * 2 * math.pi
        ca, sa, e = math.cos(a), math.sin(a), 2.0 / 2.7          # engine.ts bodyPath
        pts.append(f"{rx * math.copysign(abs(ca) ** e, ca):.1f},{ry * math.copysign(abs(sa) ** e, sa):.1f}")
    return "M" + " L".join(pts) + " Z"


def banner(version, date, titles, light):
    desk_top, desk_bottom, glow = ("#F2F2F5", "#E4E4EA", "#C9B8FF") if light else ("#0E0F12", "#15131C", "#3B2A66")
    island_x, island_w, island_h = 120, 1040, 330
    card_y, card_h = 74, 226
    left_x, left_w = island_x + 22, 560
    right_x, right_w = left_x + left_w + 16, island_x + island_w - 22 - (left_x + left_w + 16)
    mochi_x, mochi_ground, rx, ry = left_x + 120, card_y + card_h - 34, 76, 60
    jump = mochi_ground - 2 * ry - (card_y + 4)                 # the head meets the card's top
    body = superellipse(rx, ry)
    mini = superellipse(17, 13.5)

    pills = []
    for i, title in enumerate(titles[:3]):
        text, fill, stroke, mochi = PILLS[i]
        y = card_y + 34 + i * 62
        pills.append(f"""
  <g class="pill" style="animation-delay:{1.0 + i * .12:.2f}s">
   <rect x="{right_x + 22.5}" y="{y + .5}" width="{right_w - 45}" height="48" rx="24" fill="{fill}" stroke="{stroke}"/>
   <g transform="translate({right_x + 52} {y + 38})"><g class="minihop" style="animation-delay:{3.2 + i * .14:.2f}s">
    <g transform="translate(0 -13.5)"><path d="{mini}" fill="{mochi}"/>
     <circle cx="-5" cy="3" r="2" fill="#10131A"/><circle cx="5" cy="3" r="2" fill="#10131A"/></g></g></g>
   <text x="{right_x + 80}" y="{y + 31}" font-size="21" fill="{text}">{escape(title)}</text>
  </g>""")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" fill="none">
<title>What's new in Coucou for Windows {escape(version)}</title>
<style>
text{{font-family:{SANS}}}
.island{{transform-box:fill-box;transform-origin:50% 0;animation:open .9s cubic-bezier(.2,1.25,.3,1) both}}
.in{{opacity:0;animation:in .6s ease .55s forwards}}
.pill{{opacity:0;transform-box:fill-box;transform-origin:0 50%;animation:pill .5s cubic-bezier(.2,1.4,.4,1) forwards}}
@keyframes open{{from{{transform:scale(.42,.2)}}to{{transform:none}}}}
@keyframes in{{to{{opacity:1}}}}
@keyframes pill{{from{{opacity:0;transform:translateX(-10px) scale(.92)}}to{{opacity:1;transform:none}}}}

/* Mochi, a 4.4 s loop: wait, crouch, jump, bonk the card, fall, bounce, happy. */
.hop{{animation:hop 4.4s cubic-bezier(.3,0,.3,1) 1.6s infinite}}
.squash{{transform-box:fill-box;transform-origin:50% 100%;animation:squash 4.4s ease 1.6s infinite}}
.edge{{opacity:0;animation:edge 4.4s ease 1.6s infinite}}
.ver{{animation:ver 4.4s ease 1.6s infinite}}
.eyes{{animation:eyes 4.4s steps(1) 1.6s infinite}}
.happy{{opacity:0;animation:happy 4.4s steps(1) 1.6s infinite}}
.stars{{opacity:0;transform-box:fill-box;transform-origin:50% 50%;animation:stars 4.4s ease-out 1.6s infinite}}
.shadow{{transform-box:fill-box;transform-origin:50% 50%;animation:shadow 4.4s cubic-bezier(.3,0,.3,1) 1.6s infinite}}
.minihop{{animation:minihop 4.4s ease infinite}}
@keyframes hop{{
  0%,28%{{transform:translateY(0)}}
  42%{{transform:translateY(-{jump}px);animation-timing-function:cubic-bezier(.5,0,.8,.6)}}
  45%{{transform:translateY(-{jump}px)}}
  60%{{transform:translateY(0)}}
  68%{{transform:translateY(-16px)}}
  75%,100%{{transform:translateY(0)}}}}
@keyframes squash{{
  0%,22%{{transform:none}}
  30%{{transform:scale(1.15,.8)}}
  36%{{transform:scale(.9,1.12)}}
  42%{{transform:scale(1.16,.8)}}
  48%{{transform:scale(.94,1.08)}}
  60%{{transform:scale(1.2,.76)}}
  66%{{transform:scale(.96,1.05)}}
  75%{{transform:scale(1.07,.93)}}
  82%,100%{{transform:none}}}}
@keyframes edge{{0%,41%{{opacity:0}}43%{{opacity:1}}70%,100%{{opacity:0}}}}
@keyframes ver{{0%,41%{{fill:#A1A6B0}}44%,82%{{fill:#8AB4FF}}95%,100%{{fill:#A1A6B0}}}}
@keyframes eyes{{0%{{opacity:1}}12%{{opacity:0}}14%{{opacity:1}}42%{{opacity:0}}60%{{opacity:1}}75%{{opacity:0}}96%{{opacity:1}}}}
@keyframes happy{{0%{{opacity:0}}42%{{opacity:1}}60%{{opacity:0}}75%{{opacity:1}}96%{{opacity:0}}}}
@keyframes stars{{0%,42%{{opacity:0;transform:scale(.4)}}45%{{opacity:1;transform:scale(1) rotate(15deg)}}62%{{opacity:0;transform:scale(1.4) rotate(60deg)}}100%{{opacity:0}}}}
@keyframes shadow{{0%,28%{{transform:none;opacity:.55}}42%,45%{{transform:scale(.45);opacity:.15}}60%{{transform:scale(1.2);opacity:.6}}75%,100%{{transform:none;opacity:.55}}}}
@keyframes minihop{{0%,40%{{transform:none}}46%{{transform:translateY(-12px)}}52%{{transform:translateY(0) scale(1.12,.86)}}58%,100%{{transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important;opacity:1!important}}.happy,.stars,.edge{{opacity:0!important}}}}
</style>
<defs>
 <linearGradient id="desk" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{desk_top}"/><stop offset="1" stop-color="{desk_bottom}"/></linearGradient>
 <radialGradient id="glow" cx="0.92" cy="1" r="0.75"><stop offset="0" stop-color="{glow}" stop-opacity=".55"/><stop offset="1" stop-color="{glow}" stop-opacity="0"/></radialGradient>
 <linearGradient id="body" x1="0.85" y1="0.08" x2="0.1" y2="0.95"><stop offset="0" stop-color="#EDEDEF"/><stop offset="1" stop-color="#C4C5CA"/></linearGradient>
 <linearGradient id="tint" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#8AB4FF" stop-opacity=".55"/><stop offset=".7" stop-color="#8AB4FF" stop-opacity="0"/></linearGradient>
 <radialGradient id="shade" cx="0.5" cy="0.5" r="0.62"><stop offset="0.6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".2"/></radialGradient>
 <radialGradient id="light" cx="0.67" cy="0.27" r="0.3"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
 <radialGradient id="halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stop-color="#8AB4FF" stop-opacity=".28"/><stop offset="1" stop-color="#8AB4FF" stop-opacity="0"/></radialGradient>
 <clipPath id="leftcard"><rect x="{left_x}" y="{card_y}" width="{left_w}" height="{card_h}" rx="28"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="url(#desk)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>

<g class="island">
 <path d="M{island_x} 0 H{island_x + island_w} V{island_h - 46} Q{island_x + island_w} {island_h} {island_x + island_w - 46} {island_h} H{island_x + 46} Q{island_x} {island_h} {island_x} {island_h - 46} Z" fill="#000"/>
 <g class="in">
  <text x="{left_x + 8}" y="46" font-size="17" fill="#A1A6B0"><tspan font-weight="600" fill="#F3F4F6">Coucou</tspan> for Windows</text>
  <text x="{island_x + island_w - 30}" y="46" text-anchor="end" font-size="17" fill="#A1A6B0">{escape(date)}</text>

  <rect x="{left_x + .5}" y="{card_y + .5}" width="{left_w}" height="{card_h}" rx="28" fill="#16171B" stroke="#26282E"/>
  <rect x="{left_x + 28}" y="{card_y + .5}" width="{left_w - 56}" height="2" rx="1" fill="#8AB4FF" class="edge"/>
  <rect x="{right_x + .5}" y="{card_y + .5}" width="{right_w}" height="{card_h}" rx="28" fill="#16171B" stroke="#26282E"/>

  <g clip-path="url(#leftcard)">
   <ellipse cx="{mochi_x}" cy="{mochi_ground - ry}" rx="{rx * 1.7}" ry="{ry * 1.6}" fill="url(#halo)"/>
   <ellipse class="shadow" cx="{mochi_x}" cy="{mochi_ground + 4}" rx="{rx * .8}" ry="7" fill="#000" opacity=".55"/>
   <g transform="translate({mochi_x} {card_y + 10})"><g class="stars" fill="#8AB4FF">
    <path d="M-52 2 l4 -10 l4 10 l10 4 l-10 4 l-4 10 l-4 -10 l-10 -4 Z"/>
    <path d="M44 -2 l3 -8 l3 8 l8 3 l-8 3 l-3 8 l-3 -8 l-8 -3 Z"/>
    <circle cx="-16" cy="4" r="3.2"/><circle cx="20" cy="10" r="2.6"/></g></g>
   <g class="hop"><g transform="translate({mochi_x} {mochi_ground - ry})"><g class="squash">
    <path d="{body}" fill="url(#body)"/>
    <path d="{body}" fill="url(#tint)"/>
    <path d="{body}" fill="url(#shade)"/>
    <path d="{body}" fill="url(#light)"/>
    <ellipse cx="-42" cy="12" rx="12" ry="6.5" fill="#FF7896" opacity=".4"/>
    <ellipse cx="42" cy="12" rx="12" ry="6.5" fill="#FF7896" opacity=".4"/>
    <g class="eyes" fill="#1A1412"><rect x="-27" y="6" width="12" height="17" rx="6"/><rect x="15" y="6" width="12" height="17" rx="6"/></g>
    <g class="happy" stroke="#1A1412" stroke-width="5.5" stroke-linecap="round"><path d="M-30 18 Q-21 6 -12 18"/><path d="M12 18 Q21 6 30 18"/></g>
   </g></g></g>
  </g>

  <text x="{left_x + 250}" y="{card_y + 102}" font-size="52" font-weight="700" letter-spacing="-1" fill="#F3F4F6">What's new</text>
  <text x="{left_x + 252}" y="{card_y + 146}" font-size="24" fill="#A1A6B0">Version <tspan class="ver" font-weight="600">{escape(version)}</tspan></text>
  <text x="{left_x + 252}" y="{card_y + 186}" font-size="16" fill="#6B7079">github.com/{escape(REPO)}</text>
  {"".join(pills)}
 </g>
</g>
</svg>
"""


# ── Description ──────────────────────────────────────────────────────────────

def notes(version, ref):
    date, intro, features, fixes = section(version)
    for theme in ("dark", "light"):
        if not (BANNERS / f"windows-{version}-{theme}.svg").exists():
            sys.exit(f"No banner for {version}: run `python3 scripts/windows-release.py banner {version}` and commit it")
    raw = f"https://raw.githubusercontent.com/{REPO}/{ref}/.github/release-banners/windows-{version}"
    out = [
        "<picture>",
        f'  <source media="(prefers-color-scheme: dark)" srcset="{raw}-dark.svg">',
        f'  <img alt="What\'s new in Coucou for Windows {version}" src="{raw}-light.svg" width="100%">',
        "</picture>",
        "",
    ]
    if intro:
        out += [intro, ""]
    out += ["## What's new", ""]
    main, more = features[:3], features[3:]
    for title, text in main:
        out += [f"### {title}" if title else "", text, ""]
    if more:
        out += ["**Also in this version**", ""]
        out += [f"- **{t}.** {x}" if t else f"- {x}" for t, x in more]
        out += [""]
    if fixes:
        out += ["<details>", f"<summary><b>Fixes</b> ({len(fixes)})</summary>", ""]
        out += [f"- **{t}.** {x}" if t else f"- {x}" for t, x in fixes]
        out += ["", "</details>", ""]
    out += [
        "---",
        "",
        "## Install",
        "",
        f"**[Coucou-Windows-{version}-setup.exe](https://github.com/{REPO}/releases/download/windows-v{version}/Coucou-Windows-{version}-setup.exe)** (recommended)  ",
        "Installs Coucou for your account. No administrator prompt, neither now nor when Coucou updates itself.",
        "",
        f"[Coucou-Windows-{version}.msi](https://github.com/{REPO}/releases/download/windows-v{version}/Coucou-Windows-{version}.msi)  ",
        "Installs Coucou for every account on the PC, in Program Files. Windows asks for administrator rights at each install and update.",
        "",
        "> [!NOTE]",
        "> The installer isn't code-signed yet, so SmartScreen may show *Windows protected your PC*. Click **More info**, then **Run anyway**.",
        "",
        "**Already using Coucou?** It offers this version on its own, or open Settings → General → Updates → **Check now**.  ",
        "Installed with the .msi? Uninstall it in Windows Settings → Apps, then run the setup.exe: your settings stay.",
        "",
    ]
    return "\n".join(out)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("banner", "notes"):
        sys.exit(__doc__)
    cmd, version = sys.argv[1], sys.argv[2]
    if cmd == "banner":
        date, _, features, _ = section(version)
        titles = [t for t, _ in features if t][:3]
        BANNERS.mkdir(parents=True, exist_ok=True)
        for theme in ("dark", "light"):
            path = BANNERS / f"windows-{version}-{theme}.svg"
            path.write_text(banner(version, date, titles, theme == "light"), encoding="utf-8")
            print(path.relative_to(ROOT))
    else:
        ref = sys.argv[3] if len(sys.argv) > 3 else f"windows-v{version}"
        sys.stdout.write(notes(version, ref))


if __name__ == "__main__":
    main()
