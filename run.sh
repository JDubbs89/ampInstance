#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
server="${FIGHTER_SERVER_EXECUTABLE:-$script_dir/fighter_server.x86_64}"

if [[ ! -f "$server" ]]; then
	printf 'ERROR: %s not found. Upload fighter_server.x86_64 beside run.sh.\n' "$server" >&2
	exit 1
fi

if [[ ! -x "$server" ]]; then
	chmod +x "$server"
fi

exec "$server" --headless -- "$@"
