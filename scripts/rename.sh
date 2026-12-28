#!/bin/sh
# Names a new dashboard made from the template: scripts/rename.sh <id> "<Name>" <port>
set -eu
cd "$(dirname "$0")/.."
if [ $# -ne 3 ]; then
  echo 'Usage: scripts/rename.sh plant-tracker "Plant Tracker" 7240' >&2
  exit 1
fi
python3 - "$1" "$2" "$3" <<'PY'
import pathlib, re, sys

app_id, name, port = sys.argv[1:]
if not re.fullmatch(r"[a-z][a-z0-9-]{1,40}", app_id):
    sys.exit("The id can only have lowercase letters, digits and dashes")
if not re.fullmatch(r"[A-Za-z0-9 ._-]{1,60}", name):
    sys.exit("The name can only have letters, digits, spaces, dots and dashes")
if not (port.isdigit() and 1024 <= int(port) <= 65535):
    sys.exit("The port has to be from 1024 to 65535")
files = ["README.md", "dash-app.json", "Dockerfile", "docker-compose.yml", "backend/app/auth.py", "backend/app/main.py",
         "frontend/index.html", "frontend/package.json", "frontend/package-lock.json", "frontend/vite.config.ts",
         "frontend/src/App.tsx", "frontend/src/components/footer.tsx"]
for file in map(pathlib.Path, files):
    text = file.read_text()
    for old, new in (("my_dashboard", app_id.replace("-", "_")), ("my-dashboard", app_id), ("My Dashboard", name)):
        text = text.replace(old, new)
    if file.name != "package-lock.json":  # its checksums could hold these digits
        text = text.replace("7230", port)
    file.write_text(text)
PY
echo "Done. Next: a description in dash-app.json, an icon in frontend/public/favicon.svg, and this file can go."
