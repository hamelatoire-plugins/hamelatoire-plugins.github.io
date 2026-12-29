# Hamelatoire audio plugins

This repository deploys https://hamelatoire-plugins.github.io/ and every plugin's website under it. It holds no pages: they are all in [open-plugins](https://github.com/hamelatoire-plugins/open-plugins), the hub's own in `hub/` and each plugin's in `plugins/<repo>/site/`. Change them there.

`.github/workflows/pages.yml` builds the website from open-plugins' `main`, checks it and deploys it. It runs when a page changes there, or by hand.

**Never archive, rename or delete this repository.** Its name gives the websites their address, and an archived repository can't deploy. The reasons are in open-plugins' ADR 0016.
