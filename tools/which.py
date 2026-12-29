"""Finds out which plugins have to be looked at: those that are new here, and those whose source has
a newer version than the list.

    python tools/which.py [NAME...]     these have to be looked at in any case

It prints `plugins=[...]`, as GitHub wants it. Everything else goes to the log.
"""

import json
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

from check import HERE, Refused, clone, git, request


def numbers(version):
    """Three numbers, or something that comes before all others."""
    parts = str(version).split(".")
    is_fine = len(parts) == 3 and all(part.isascii() and part.isdigit() for part in parts)
    return tuple(int(part) for part in parts) if is_fine else (-1,)


def newest(plugin):
    """The commit that the source has now."""
    found = subprocess.run(["git", "ls-remote", plugin["source"], plugin.get("branch", "HEAD")],
                           encoding="utf-8", capture_output=True, check=False, timeout=60)
    if found.returncode or not found.stdout:
        raise Refused("nobody can reach its source any more")
    return found.stdout.split("\t")[0]


def newest_version(plugin):
    """The version that the source has now. Only one small file has to come for that."""
    with tempfile.TemporaryDirectory() as place:
        place = Path(place) / "source"
        clone(plugin, place, "--no-checkout", "--filter=blob:none")
        folder = plugin.get("folder", ".")
        path = "plugin.toml" if folder == "." else f"{folder}/plugin.toml"
        return tomllib.loads(git(place, "show", f"HEAD:{path}")).get("version")


def why_look(plugin, known, commit_now=newest, version_now=newest_version):
    """Why somebody has to look at a plugin, or nothing."""
    if known is None:
        return "it is new"
    waits = known.get("waits")
    if waits and waits["version"] in plugin.get("read", {}):
        return f"somebody has read {waits['version']}"
    commit = commit_now(plugin)
    if commit in (known["commit"], waits and waits["commit"]):
        return None
    version = version_now(plugin)
    newer_than = max([known["version"], waits["version"]] if waits else [known["version"]], key=numbers)
    if numbers(version) > numbers(newer_than):
        return f"{version} comes after {newer_than}"
    return None


def main():
    due = []
    for path in sorted((HERE / "plugins").glob("*.toml")):
        name, known = path.stem, HERE / "checked" / f"{path.stem}.json"
        try:
            entry = json.loads(known.read_text(encoding="utf-8")) if known.is_file() else None
            why = "somebody has asked for it" if name in sys.argv[1:] else why_look(request(name), entry)
        except (Refused, OSError, ValueError, subprocess.SubprocessError) as error:
            print(f"::warning::{name}: {error}", file=sys.stderr)
            continue
        print(f"{name}: {why or 'nothing new'}", file=sys.stderr)
        if why:
            due.append(name)
    print(f"plugins={json.dumps(due)}")


if __name__ == "__main__":
    main()
