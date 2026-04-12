#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"

PLUGIN_NAME="goalgate"
PLUGIN_SRC="$REPO_ROOT/plugins/$PLUGIN_NAME"
PLUGIN_DEST="$HOME/.codex/plugins/$PLUGIN_NAME"
MARKETPLACE_PATH="$HOME/.agents/plugins/marketplace.json"

if [[ ! -d "$PLUGIN_SRC" ]]; then
  echo "Goal Gate plugin directory not found: $PLUGIN_SRC" >&2
  exit 1
fi

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required to update the personal marketplace file." >&2
  exit 1
fi

mkdir -p "$HOME/.codex/plugins" "$HOME/.agents/plugins"

TMP_DIR="$(mktemp -d)"
cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

cp -R "$PLUGIN_SRC" "$TMP_DIR/$PLUGIN_NAME"
find "$TMP_DIR/$PLUGIN_NAME" -type d -name "__pycache__" -prune -exec rm -rf {} +

rm -rf "$PLUGIN_DEST"
mv "$TMP_DIR/$PLUGIN_NAME" "$PLUGIN_DEST"

export MARKETPLACE_PATH
python3 <<'PY'
import json
import os
from pathlib import Path

marketplace_path = Path(os.environ["MARKETPLACE_PATH"])

entry = {
    "name": "goalgate",
    "source": {
        "source": "local",
        "path": "./.codex/plugins/goalgate",
    },
    "policy": {
        "installation": "AVAILABLE",
        "authentication": "ON_INSTALL",
    },
    "category": "Coding",
}

if marketplace_path.exists():
    data = json.loads(marketplace_path.read_text())
else:
    data = {
        "name": "personal-local",
        "interface": {
            "displayName": "Personal Plugins",
        },
        "plugins": [],
    }

data.setdefault("name", "personal-local")
interface = data.setdefault("interface", {})
interface.setdefault("displayName", "Personal Plugins")
plugins = data.setdefault("plugins", [])

for plugin in plugins:
    if plugin.get("name") == entry["name"]:
        plugin["source"] = entry["source"]
        plugin["policy"] = entry["policy"]
        plugin["category"] = entry["category"]
        break
else:
    plugins.append(entry)

marketplace_path.write_text(json.dumps(data, indent=2) + "\n")
PY

cat <<EOF
Goal Gate installed to: $PLUGIN_DEST
Personal marketplace updated: $MARKETPLACE_PATH

Next steps:
1. Restart Codex.
2. Open /plugins and install or enable Goal Gate from your personal marketplace.
3. Invoke it with: \$goalgate <task>
EOF
