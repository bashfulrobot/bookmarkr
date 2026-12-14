#!/usr/bin/env bash
# Registers the native messaging host for Chrome. Load extension/ via chrome://extensions
# (Developer mode > Load unpacked) once; the ID is fixed by the manifest "key".
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
py="$(command -v python3)"
id="$(python3 -I - "$here/extension/manifest.json" <<'P'
import json,sys,base64,hashlib
k=base64.b64decode(json.load(open(sys.argv[1]))['key'])
print(''.join(chr(ord('a')+int(c,16)) for c in hashlib.sha256(k).hexdigest()[:32]))
P
)"
dir="$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts"
mkdir -p "$dir" "$HOME/.local/bin"
# Refuse to register a repo dir another user can write to.
[ "$(stat -f %u "$here")" = "$(id -u)" ] && [ -z "$(find "$here" -maxdepth 0 -perm -020 -o -maxdepth 0 -perm -002)" ] || { echo "refusing: $here not owned by you or group/other writable" >&2; exit 1; }
# Chrome launches the host with a bare env: pin the interpreter in a private launcher.
lib="$HOME/.local/libexec/bookmarkr"; install -m 700 -d "$lib"
printf '#!/bin/sh
exec "%s" -I "%s/host/bookmarkr-host"
' "$py" "$here" > "$lib/launch"; chmod 700 "$lib/launch"
python3 -I - "$dir/com.bashfulrobot.bookmarkr.json" "$lib/launch" "$id" <<'P'
import json,sys
json.dump({"name":"com.bashfulrobot.bookmarkr","description":"bookmarkr host","path":sys.argv[2],"type":"stdio","allowed_origins":["chrome-extension://%s/"%sys.argv[3]]},open(sys.argv[1],"w"))
P
ln -sf "$here/cli/bm" "$HOME/.local/bin/bm"
echo "extension id: $id"; echo "host manifest: $dir/com.bashfulrobot.bookmarkr.json"; echo "cli: ~/.local/bin/bm"
