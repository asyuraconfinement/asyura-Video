#!/usr/bin/env bash
# Start a new Asyura Confinement testimonial video in the house style.
# Usage: tools/new-customer.sh <slug>      e.g. tools/new-customer.sh aisyah
# Copies edlin-testimoni/ (the approved reference) to <slug>-testimoni/, without renders or
# footage proxies. Then follow ASYURA-TESTIMONI-STYLE.md section 5 to swap in the new customer.
set -euo pipefail
slug="${1:?usage: tools/new-customer.sh <slug>}"
[[ "$slug" =~ ^[a-z0-9-]+$ ]] || { echo "slug must be lowercase letters, digits, dashes"; exit 1; }
root="$(cd "$(dirname "$0")/.." && pwd)"
src="$root/edlin-testimoni"
dst="$root/${slug}-testimoni"
[ -e "$dst" ] && { echo "$dst already exists"; exit 1; }

mkdir -p "$dst"
tar -C "$src" --exclude=./renders --exclude=./.hyperframes --exclude='./assets/video/*.mp4' -cf - . | tar -C "$dst" -xf -
mkdir -p "$dst/assets/video" "$dst/renders"

python3 - "$dst" "$slug" <<'PY'
import json, sys, datetime, pathlib
d, slug = pathlib.Path(sys.argv[1]), sys.argv[2]
name = f"{slug}-testimoni"
m = json.loads((d / "meta.json").read_text())
m.update(id=name, name=name, createdAt=datetime.datetime.now(datetime.timezone.utc).isoformat())
(d / "meta.json").write_text(json.dumps(m, indent=2) + "\n")
p = json.loads((d / "package.json").read_text())
p["name"] = name
(d / "package.json").write_text(json.dumps(p, indent=2) + "\n")
PY

echo "Created $dst"
echo "Still Edlin's (replace them, see ASYURA-TESTIMONI-STYLE.md section 5):"
grep -rlE 'Edlin|edlin|Fatin' "$dst/index.html" "$dst/compositions" | sed "s|$root/|  |"
ls "$dst/assets/img" | sed 's/^/  assets\/img\//'
