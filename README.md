# Hamelatoire audio plugins

The hub page for my free, open-source audio plugins, served at https://hamelatoire-plugins.github.io/.

## How it's published

`.github/workflows/pages.yml` builds the website from this repository's `main` and the plugin sites
that `HUB_SITES` names in open-plugins, checks it and deploys it. It deploys once the Pages source
here is "GitHub Actions"; until then Pages serves `main` as it is. The reasons are in open-plugins'
ADR 0016.

## Changes and releases

`main` only takes changes through a pull request. A merged pull request labelled
`release:patch`, `release:minor` or `release:major` is tagged and published as a GitHub
release; without a label it just goes live on the site.

## Release bot

`.github/workflows/release-bot.yml` runs every hour with the release bot GitHub App. When a plugin
marked "Coming soon" gets its first release and its site is live, `scripts/sync_releases.py`
switches the card to Download in a pull request that merges by itself. A released plugin with no
card gets an issue, and a draft card from Claude when `CLAUDE_CODE_OAUTH_TOKEN` is set. The released
plugins come from `https://hamelatoire-plugins.github.io/open-plugins/releases.json`. Open Lo-fi
is never added. The reasons are in the bundle's ADR 0011.
