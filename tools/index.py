"""Makes the list that LANlah and the website read.

    python tools/index.py OUT [STARS]

STARS is a file with how many people like which plugin, by its name.
"""

import json
import sys
import time
import tomllib
from datetime import datetime
from pathlib import Path

from rate import rate

HERE = Path(__file__).resolve().parent.parent
FILES = "https://github.com/Alyaqdhans/LANlah-plugins/releases/download"
FIELDS = ["id", "version", "name", "about", "icon", "author", "license", "source", "size", "hash",
          "needs", "web", "kinds"]


def moment(text):
    return int(datetime.fromisoformat(text).timestamp() * 1000)


def file_of(entry, version, name):
    return f"{FILES}/{entry['id']}-{version}/{name}"


def index(stars=None, now=None):
    stars = stars or {}
    plugins = []
    for path in sorted((HERE / "checked").glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        request = HERE / "plugins" / f"{path.stem}.toml"
        if not request.is_file():
            # Somebody has taken it out of the list.
            continue
        plugin = tomllib.loads(request.read_text(encoding="utf-8"))
        offer = {field: entry[field] for field in FIELDS}
        offer["file"] = file_of(entry, entry["version"], f"{entry['id']}.lanlah")
        offer["rating"] = rate(entry, plugin, now)
        offer["added"] = moment(entry["added"])
        offer["palettes"] = entry.get("palettes", [])
        offer["pictures"] = [{**picture, "file": file_of(entry, entry["version"], picture["file"])}
                             for picture in entry.get("pictures", [])]
        offer["versions"] = [{"version": one["version"], "listed": moment(one["checked"]), "size": one["size"],
                              "file": file_of(entry, one["version"], f"{entry['id']}.lanlah")}
                             for one in entry.get("versions", [])]
        offer["stars"] = stars.get(entry["id"], 0)
        if "issue" in entry:
            offer["talk"] = entry["issue"]
        if "rests" in plugin:
            offer["rests"] = plugin["rests"]
        plugins.append(offer)
    harmful = tomllib.loads((HERE / "harmful.toml").read_text(encoding="utf-8")).get("plugin", [])
    return {
        "format": 1,
        "made": int(time.time() * 1000),
        "plugins": plugins,
        "harmful": [{"plugin": harm["id"], "versions": harm.get("versions", []), "why": harm["why"]}
                    for harm in harmful],
    }


def main():
    stars = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")) if len(sys.argv) > 2 else {}
    text = json.dumps(index(stars), ensure_ascii=False, separators=(",", ":"))
    Path(sys.argv[1]).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
