#!/usr/bin/env bash
# Registers the native messaging host for Chrome. Load extension/ via chrome://extensions
# (Developer mode > Load unpacked) once; the ID is fixed by the manifest "key".
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
py="$(command -v python3)"
id="$(python3 - "$here/extension/manifest.json" <<'P'
import json,sys,base64,hashlib
k=base64.b64decode(json.load(open(sys.argv[1]))['key'])
print(''.join(chr(ord('a')+int(c,16)) for c in hashlib.sha256(k).hexdigest()[:32]))
P
)"
dir="$HOME/Library/Application Support/Google/Chrome/NativeMessagingHosts"
mkdir -p "$dir" "$HOME/.local/bin"
# Chrome launches the host with a bare env: pin the interpreter.
printf '#!/bin/sh\nexec "%s" "%s/host/bookmarkr-host"\n' "$py" "$here" > "$here/host/.launch"; chmod +x "$here/host/.launch"
cat > "$dir/com.bashfulrobot.bookmarkr.json" <<J
{"name":"com.bashfulrobot.bookmarkr","description":"bookmarkr host","path":"$here/host/.launch","type":"stdio","allowed_origins":["chrome-extension://$id/"]}
J
ln -sf "$here/cli/bm" "$HOME/.local/bin/bm"
echo "extension id: $id"; echo "host manifest: $dir/com.bashfulrobot.bookmarkr.json"; echo "cli: ~/.local/bin/bm"
