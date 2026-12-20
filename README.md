# bookmarkr

Manage Chrome bookmarks from the shell. A small Chrome extension exposes `chrome.bookmarks` to a local CLI, so changes go through Chrome's own model and sync cleanly. Editing Chrome's synced bookmark file directly does not work: Chrome reverts it.

```
bm CLI --unix socket (0600)--> native host --stdio--> extension --> chrome.bookmarks
```

## Install

1. `./install.sh` registers the native messaging host and links `bm` into `~/.local/bin`.
2. In `chrome://extensions`, enable Developer mode, click Load unpacked, pick `extension/`. The extension ID is fixed by the manifest `key`.

macOS and Chrome only. Chrome must be running for `bm` to reach it.

## Use

```
bm tree [--urls]                      show folders (and links)
bm find <text>                        search url/title
bm dupes                              duplicate URLs
bm diff-safari                        Safari bookmarks missing from Chrome
bm export [file]                      dump the tree as JSON
bm add <url> <title> <folder>         add a bookmark
bm move <match> <folder>              move matching bookmarks
bm mkdir <folder/path>
bm rename <folder> <new name>
bm mvdir <folder> <parent folder>     move a whole folder
bm rm <match> [--folder F] [--id ID]  delete bookmarks (never folders); needs --apply --delete
bm rm-empty [--delete]                list (or delete) empty folders
```

Folders are title paths, e.g. `"Other Bookmarks/Kong/Dashboards"`.

Safety: every mutation is a dry run until you add `--apply`. Each apply first writes a full tree backup to `~/.local/state/bookmarkr/backups/`. Deletes also need `--delete`. `bm rm` matches a substring of url plus title (or exact `--id`), refuses an empty match, never touches folders, and removes by id one bookmark at a time. Deletes sync to every device; the backup JSON is the only undo. The socket is mode 0600 under `~/.local/state/bookmarkr/`; nothing listens on the network.

## Test

`python3 tests/test_host.py` checks the host protocol with a fake extension.

## License

MIT
