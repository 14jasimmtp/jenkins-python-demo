#!/bin/sh
set -eu
printf 'Node: %s\n' "${NODE_NAME:-local}"
printf 'Build: %s\n' "${BUILD_NUMBER:-local}"
printf 'Workspace: %s\n' "$PWD"
if [ -n "${GIT_COMMIT:-}" ]; then
    printf 'Commit: %s\n' "$GIT_COMMIT"
fi

# Remove a previous artifact so a failed run cannot reuse it.
mkdir -p dist
rm -f dist/order.zip
python3 -B -m unittest -v test_app
python3 -B app.py
python3 -m zipfile -c dist/order.zip app.py
echo 'Created dist/order.zip'
