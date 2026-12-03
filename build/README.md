# Build

There are no sources for this app: `../index.html` is maintained as a single file. This folder holds the two patch scripts that turned the previous `index.html` into the current one:

- `patch_attach.py` adds attach files to Ask Claude and the one Ask Claude button (inputs in `shared/`), then runs the store's `data/apply_install_prompt.py` and `data/i18n/apply.py`.
- `patch_copy_prompt.py` puts the store's `data/install-prompt.js` into the page and makes every Claude entry offer "make your own copy" when Claude is off in a shared copy.

Both are idempotent (a file that already has the change is left alone) and patch `$STORE_REPO/apps/whiteboard/index.html` in place, or the path given as the first argument. `$STORE_REPO` is a placeholder for a checkout of [Claude AppStore](https://github.com/fengyiqicoder/claude-appstore). `patch_attach.py` keeps a copy of the file it started from as `index.prepatch.html` next to itself.

Checked on 2026-12-03: run in this order on the previous commit's `index.html`, they reproduce the current `index.html` and `../i18n/whiteboard.json` byte for byte.
