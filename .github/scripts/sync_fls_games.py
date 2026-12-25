#!/usr/bin/env python3
"""Sets the Game dropdown of the FLS Games template (flsgamesconfig.json) from what FLSReleases
has released.

A game is offered when its catalog entry, games/<slug>/manifest.json, has a Linux server that
this template can run (<slug>-linux-server.zip holding <slug>-server.x86_64), and the
<slug>-current release has that zip to download. Games with a template of their own, such as
Super Smashnock, name their server differently and so stay out.

FLSReleases is public, so this needs no token; GITHUB_TOKEN, when set, only raises the API's
rate limit. A game is removed only when FLSReleases clearly no longer offers it: any network
error stops the run and changes nothing.

    python3 .github/scripts/sync_fls_games.py [--check]

--check reports what would change and exits 1 if anything would, without writing.
"""

import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

RELEASES = "JDubbs89/FLSReleases"
CONFIG = Path(__file__).resolve().parents[2] / "flsgamesconfig.json"
FIELD = "Game"


def request(url: str, method: str = "GET") -> urllib.request.Request:
    headers = {"User-Agent": "ampInstance-sync"}
    token = os.environ.get("GITHUB_TOKEN")
    if token and url.startswith("https://api.github.com/"):
        headers["Authorization"] = f"Bearer {token}"
    return urllib.request.Request(url, headers=headers, method=method)


def get_json(url: str):
    with urllib.request.urlopen(request(url), timeout=30) as response:
        return json.load(response)


def exists(url: str) -> bool:
    """Whether a public download is there. Only "not found" counts as no; other errors stop the run."""
    try:
        with urllib.request.urlopen(request(url, "HEAD"), timeout=30):
            return True
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return False
        raise


def offered_games() -> dict[str, str]:
    """slug -> title, for every game this template can run."""
    entries = get_json(f"https://api.github.com/repos/{RELEASES}/contents/games?ref=main")
    games = {}
    for entry in entries:
        if entry["type"] != "dir":
            continue
        slug = entry["name"]
        try:
            manifest = get_json(f"https://raw.githubusercontent.com/{RELEASES}/main/games/{slug}/manifest.json")
        except urllib.error.HTTPError as error:
            if error.code == 404:
                print(f"skip {slug}: no manifest.json")
                continue
            raise
        server = manifest.get("platforms", {}).get("linux", {}).get("server") or {}
        if server.get("asset") != f"{slug}-linux-server.zip" or server.get("executable") != f"{slug}-server.x86_64":
            print(f"skip {slug}: no Linux server this template can run (it may have a template of its own)")
            continue
        url = f"https://github.com/{RELEASES}/releases/download/{slug}-current/{slug}-linux-server.zip"
        if not exists(url):
            print(f"skip {slug}: {slug}-current has no {slug}-linux-server.zip yet")
            continue
        games[slug] = str(manifest.get("title") or slug)
    return dict(sorted(games.items(), key=lambda item: item[1].lower()))


def main() -> int:
    check = "--check" in sys.argv[1:]
    text = CONFIG.read_text(encoding="utf-8")
    config = json.loads(text)
    field = next(setting for setting in config if setting.get("FieldName") == FIELD)
    games = offered_games()
    if not games:
        # Never leave the panel with an empty dropdown: more likely FLSReleases is broken than empty.
        print("No game can be offered, so nothing was changed.", file=sys.stderr)
        return 1
    field["EnumValues"] = games
    if field.get("DefaultValue") not in games:
        field["DefaultValue"] = next(iter(games))
    result = json.dumps(config, indent=4, ensure_ascii=False) + "\n"
    if result == text:
        print("The dropdown is up to date: " + ", ".join(games.values()))
        return 0
    print("The dropdown becomes: " + ", ".join(games.values()) + f" (default {field['DefaultValue']})")
    if check:
        return 1
    CONFIG.write_text(result, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
