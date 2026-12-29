#!/usr/bin/env python3
"""Keep the hub's cards in step with the plugins' releases (the release bot).

For every released plugin, from https://hamelatoire-plugins.github.io/open-plugins/releases.json, which
lists each one and its version (open-plugins ADR 0020), wherever it's released:

- a card still marked "Coming soon" is switched to released: badge and "isn't out yet" text
  removed, thumbnail and title pointed at the plugin's site, "Follow on GitHub" replaced by
  Download and Source. Only once the plugin's site is live with a #download anchor.
- a plugin with no card is reported as needing one: a card needs a category and a description,
  which is a judgement call, not a text substitution.

Writes index.html in place and a JSON report to --report:
  {"tags": {repo: tag}, "released": [repo...], "needs_card": [repo...], "unsure": [{"repo", "reason"}...]}

A list that can't be read stops it, with index.html left as it was. Standard library only.
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request

ORG = "hamelatoire-plugins"
SITE = f"https://{ORG}.github.io"
RELEASES = f"{SITE}/open-plugins/releases.json"
# Never put these on the hub: the bundle, and plugins kept private (Open Lo-fi).
SKIP = {"open-plugins-bundle", "open-lofi"}

ARTICLE = re.compile(r'<article class="plugin">.*?</article>', re.S)
BADGE = re.compile(r'\s*<span class="badge">Coming soon</span>')
UNRELEASED_SENTENCE = re.compile(
    r"\s*[^.<>]*(?:Coming soon|isn't out yet|is not out yet|not released yet)[^.<>]*\.", re.I
)


def released_plugins():
    """{plugin: tag}. A fault raises: read as "nothing released", it would hide a real one."""
    with urllib.request.urlopen(RELEASES, timeout=30) as resp:
        versions = json.load(resp)
    if not versions:
        raise ValueError(f"{RELEASES} lists no plugin, which can't be right")
    return {repo: f"v{version}" for repo, version in sorted(versions.items()) if repo not in SKIP}


def site_ready(repo):
    """The plugin's own page is live and has the anchor the Download button uses."""
    try:
        with urllib.request.urlopen(f"{SITE}/{repo}/", timeout=30) as resp:
            return resp.status == 200 and 'id="download"' in resp.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError):
        return False


def card_for(html, repo):
    """The <article> whose links name this repo exactly (open-compressor isn't
    open-multiband-compressor)."""
    pattern = re.compile(rf'(?:{re.escape(SITE)}/{re.escape(repo)}/|github\.com/{ORG}/{re.escape(repo)}")')
    matches = [m for m in ARTICLE.finditer(html) if pattern.search(m.group(0))]
    return matches


def is_unreleased(card):
    return "Coming soon" in card or "Follow on GitHub" in card or "isn't out yet" in card


def release_card(card, repo):
    site = f"{SITE}/{repo}/"
    source = f"https://github.com/{ORG}/{repo}"
    card = BADGE.sub("", card)
    card = re.sub(r"(<p>)(.*?)(</p>)", lambda m: m.group(1) + UNRELEASED_SENTENCE.sub("", m.group(2)).strip() + m.group(3), card, flags=re.S)
    # Thumbnail and title point at the plugin's site, not the repository.
    card = card.replace(f'<a class="thumb" href="{source}">', f'<a class="thumb" href="{site}">')
    card = card.replace(f'<h3><a href="{source}">', f'<h3><a href="{site}">')
    card = re.sub(r"<h3>(?!<a )(.*?)</h3>", rf'<h3><a href="{site}">\1</a></h3>', card, flags=re.S)
    # "Follow on GitHub" becomes Download and Source, keeping the line's indentation.
    card = re.sub(
        rf'([ \t]*)<a class="button(?: primary)?" href="{re.escape(source)}/?">Follow on GitHub</a>',
        lambda m: (
            f'{m.group(1)}<a class="button primary" href="{site}#download">Download</a>\n'
            f'{m.group(1)}<a class="button" href="{source}">Source</a>'
        ),
        card,
    )
    return card


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--html", default="index.html")
    ap.add_argument("--report", default="release-bot-report.json")
    args = ap.parse_args()

    with open(args.html, encoding="utf-8", newline="") as f:
        html = f.read()
    released = released_plugins()
    report = {"tags": released, "released": [], "needs_card": [], "unsure": []}

    for repo, tag in released.items():
        cards = card_for(html, repo)
        if not cards:
            report["needs_card"].append(repo)
            continue
        if len(cards) > 1:
            report["unsure"].append({"repo": repo, "reason": f"{len(cards)} cards on the hub"})
            continue
        card = cards[0].group(0)
        if not is_unreleased(card):
            continue
        if not site_ready(repo):
            report["unsure"].append({"repo": repo, "reason": f"{tag} is out but {SITE}/{repo}/ isn't live with #download yet"})
            continue
        new = release_card(card, repo)
        if is_unreleased(new) or 'href="' + f"{SITE}/{repo}/#download" not in new:
            report["unsure"].append({"repo": repo, "reason": "the card's shape is unusual; switch it by hand"})
            continue
        html = html.replace(card, new)
        report["released"].append(repo)
        print(f"{repo}: card switched to released ({tag})")

    with open(args.html, "w", encoding="utf-8", newline="") as f:
        f.write(html)
    with open(args.report, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    sys.exit(main())
