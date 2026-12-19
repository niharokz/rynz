#!/bin/sh
# Build a rynz site and copy it to a server — written by `rynz init-ci rsync`.
# Usage: ./deploy.sh user@host:/var/www/site
set -eu
target="${1:?usage: ./deploy.sh user@host:/path}"
rynz build --check
rsync -az --delete public/ "$target/"
echo "deployed to $target"
