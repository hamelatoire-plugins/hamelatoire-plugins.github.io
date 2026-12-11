# Hamelatoire audio plugins

The hub page for my free, open-source audio plugins, served at https://hamelatoire-plugins.github.io/.

## Changes and releases

`main` only takes changes through a pull request. A merged pull request labelled
`release:patch`, `release:minor` or `release:major` is tagged and published as a GitHub
release; without a label it just goes live on the site.

## Release bot

`.github/workflows/release-bot.yml` runs every hour with the release bot GitHub App. When a plugin
marked "Coming soon" gets its first release and its site is live, `scripts/sync_releases.py`
switches the card to Download in a pull request that merges by itself. A released plugin with no
card gets an issue, and a draft card from Claude when `CLAUDE_CODE_OAUTH_TOKEN` is set. Open Lo-fi
is never added. The reasons are in the bundle's ADR 0011.
