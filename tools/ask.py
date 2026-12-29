"""Understands the form with which somebody adds a plugin, and writes it into the list.

FORM is what they have written. Whatever is wrong with it is answered right there.
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

from check import HERE, Refused, fetch, manifest
from which import numbers


def answers(form):
    """What stands below every heading of the form."""
    parts = re.split(r"^### +(.+?)\s*$", form.replace("\r\n", "\n"), flags=re.MULTILINE)
    found = {title.strip().lower(): text.strip() for title, text in zip(parts[1::2], parts[2::2])}
    return {title: "" if text == "_No response_" else text for title, text in found.items()}


def understand(form):
    """The source, the folder and the branch that somebody has written down."""
    said = answers(form)
    source = said.get("source", "").split()
    if not source:
        raise Refused("The address of the source is missing.")
    # People copy whatever stands in their browser.
    address = re.fullmatch(r"(?:https?://)?(?:www\.)?((?:github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+?)"
                           r"(?:\.git)?/?(?:(?:/-)?/(?:tree|src/branch)/([\w./-]+?))?/?", source[0])
    if not address:
        raise Refused("The source has to be the address of a public repository on GitHub, GitLab or Codeberg, "
                      "such as https://github.com/you/dice")
    folder = said.get("folder", "").strip().strip("/") or "."
    branch = None
    if address.group(2):
        branch, _, inside = address.group(2).partition("/")
        if folder == "." and inside:
            folder = inside.strip("/")
    if folder != "." and not re.fullmatch(r"[\w][\w ./-]*", folder) or ".." in Path(folder).parts:
        raise Refused("The folder has to be a path inside of the repository, such as plugins/dice")
    return "https://" + address.group(1), folder, branch


def add(form):
    """Writes the plugin into the list. Returns its name."""
    source, folder, branch = understand(form)
    plugin = {"source": source, "folder": folder}
    if branch:
        plugin["branch"] = branch
    with tempfile.TemporaryDirectory() as place:
        try:
            inside, commit = fetch(plugin, Path(place) / "source")
        except Refused:
            # The name of a branch can have a slash in it. Then the usual one has to do.
            plugin.pop("branch", None)
            inside, commit = fetch(plugin, Path(place) / "again")
        try:
            about = manifest(inside)
            name, version = str(about.get("id", "")), str(about.get("version", ""))
        except tomllib.TOMLDecodeError as error:
            raise Refused(f"plugin.toml cannot be read: {error}") from error
    if not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{0,38}[a-z0-9])?", name):
        raise Refused("`id` in plugin.toml has to consist of small letters, digits and hyphens, up to 40")
    if numbers(version) == (-1,):
        raise Refused("`version` in plugin.toml has to consist of three numbers, such as 1.0.0")
    path = HERE / "plugins" / f"{name}.toml"
    if path.is_file():
        known = tomllib.loads(path.read_text(encoding="utf-8"))
        if known["source"] != source:
            raise Refused(f"There is another plugin with the name `{name}` already. Please choose another `id`.")
        raise Refused(f"`{name}` is in the list already. New versions are found by themselves within six hours.")
    lines = [f"source = {json.dumps(source)}", f"folder = {json.dumps(folder)}"]
    if "branch" in plugin:
        lines.append(f"branch = {json.dumps(plugin['branch'])}")
    lines += ["", "# Whoever has read the source at exactly this commit takes the # away.",
              "# [read]", f'# "{version}" = "{commit}"']
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return name


def main():
    try:
        name = add(os.environ["FORM"])
    except Refused as why:
        text = f"{why}\n\nCorrect the form above, and somebody looks again within minutes.\n"
        subprocess.run(["gh", "issue", "comment", os.environ["NUMBER"], "--body-file", "-", "--edit-last",
                        "--create-if-none"], input=text, encoding="utf-8", check=True)
        print(f"::notice::{why}")
        return
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as file:
        file.write(f"plugin={name}\nbranch=add/{name}\n")


if __name__ == "__main__":
    sys.exit(main())
