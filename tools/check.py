"""Looks at a plugin before it gets into the list.

    python tools/check.py build ID OUT      get the source, build it and pack it into OUT/ID.lanlah
    python tools/check.py try ID OUT        look at the source and at the package, and try it
    python tools/check.py scan OUT          look for new weaknesses in everything that is listed

The first one runs whatever the source says, so it only ever happens on a computer that is thrown
away, and nothing but the package leaves it. The second one runs on another computer. It only
reads the source, and the plugin runs in the sandbox of LANlah. The result is OUT/ID.json, and its
pictures next to that, for which it needs Pillow.

LANLAH says where the program of LANlah is.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
LANLAH = os.environ.get("LANLAH", "lanlah")
# What says exactly which versions of other things go into a plugin.
PINS = ["Cargo.lock", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "go.sum", "uv.lock"]
# What cannot be seen in a source, and has no business there: marks that change the order of what
# is read, and letters without a shape. Some of them are fine in texts, but not many in a row.
UNSEEN = re.compile("[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e01ef\ufe00-\ufe0e]{2,}|[\u202d\u202e]"
                    "|[\u200b\u2060-\u2064\u3164\uffa0]{3,}")
# The flags of England, Scotland and Wales are written with some of those.
FLAGS = re.compile("\U0001f3f4\U000e0067\U000e0062"
                   "(?:\U000e0065\U000e006e\U000e0067|\U000e0073\U000e0063\U000e0074|\U000e0077\U000e006c\U000e0073)"
                   "\U000e007f")
# Files that nobody can read are looked at by name only.
BINARY = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".jxl", ".gif", ".ico", ".wav", ".ttf", ".otf", ".wasm"}
MEDIA = BINARY - {".wasm"}
KINDS = ["button", "command", "panel", "card", "key", "noise", "effect", "colours", "fonts",
         "sounds", "language"]


class Refused(Exception):
    """Something that whoever wants to add a plugin has to change."""


def run(*command, **options):
    return subprocess.run([str(part) for part in command], check=True, encoding="utf-8", **options)


def request(name):
    """What the list knows about a plugin."""
    path = HERE / "plugins" / f"{name}.toml"
    plugin = tomllib.loads(path.read_text(encoding="utf-8"))
    address = plugin.get("source", "")
    if not re.fullmatch(r"https://(github\.com|gitlab\.com|codeberg\.org)/[\w.-]+/[\w.-]+", address):
        raise Refused("source: the address of a public repository on GitHub, GitLab or Codeberg")
    folder = plugin.get("folder", ".")
    if folder.startswith("/") or ".." in Path(folder).parts:
        raise Refused("folder: a path inside of the repository")
    for version, commit in plugin.get("read", {}).items():
        if not re.fullmatch("[0-9a-f]{40}", commit):
            raise Refused(f"read: {version} needs all 40 letters of the commit")
    return plugin


# Nothing in a source runs while it comes, and nobody asks for a password.
QUIET = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"}


def git(place, *command):
    return run("git", "-c", "core.symlinks=false", "-C", place, *command, env=QUIET,
               capture_output=True).stdout.strip()


def clone(plugin, place, *how):
    branch = ["--branch", plugin["branch"]] if "branch" in plugin else []
    try:
        run("git", "-c", "core.symlinks=false", "clone", "--quiet", "--depth", "1", *how, *branch,
            plugin["source"], place, env=QUIET)
    except subprocess.CalledProcessError as error:
        raise Refused("source: nobody can get it. Is the repository public?") from error


def go_to(place, commit):
    """Takes one certain commit, and not whatever is the newest by now."""
    try:
        git(place, "fetch", "--quiet", "--depth", "1", "origin", commit)
        git(place, "checkout", "--quiet", "--detach", "FETCH_HEAD")
    except subprocess.CalledProcessError as error:
        raise Refused(f"source: it does not have the commit {commit} any more") from error


def fetch(plugin, place):
    """Gets the source. Returns the folder of the plugin and the commit. If somebody has read this
    version, it is exactly what they have read, whatever has happened to the source since then."""
    clone(plugin, place)
    folder = place / plugin.get("folder", ".")
    if not (folder / "plugin.toml").is_file():
        raise Refused(f"there is no plugin.toml in {plugin.get('folder', '.')}")
    version = manifest(folder).get("version")
    if commit := plugin.get("read", {}).get(version):
        go_to(place, commit)
        if manifest(folder).get("version") != version:
            raise Refused(f"the commit {commit} that somebody has read is not version {version}")
    return folder, git(place, "rev-parse", "HEAD")


def manifest(folder):
    return tomllib.loads((folder / "plugin.toml").read_text(encoding="utf-8"))


def has_code(about):
    return any(about.get(kind) for kind in KINDS[:7]) or bool(about.get("needs")) or "page" in about


def build(name, out):
    with tempfile.TemporaryDirectory() as place:
        folder, commit = fetch(request(name), Path(place) / "source")
        about = manifest(folder)
        print(f"{name} {about.get('version')} at {commit}")
        out.mkdir(parents=True, exist_ok=True)
        keys = Path(place) / "keys"
        if has_code(about):
            how = about.get("build", {})
            if not how.get("run") or not how.get("code"):
                raise Refused("plugin.toml does not say how it is built: `run` and `code` below [build]")
            if (folder / how["code"]).exists():
                raise Refused(f"{how['code']} is in the source already. Take it out, so that it is really made from "
                              "the rest")
            if (folder / "Cargo.toml").is_file() and shutil.which("rustup"):
                # A source can ask for a version of Rust that was not here yet.
                run("rustup", "target", "add", "wasm32-wasip2", cwd=folder)
            run(LANLAH, "plugin", "build", folder, "--data", keys)
        run(LANLAH, "plugin", "pack", folder, out / f"{name}.lanlah", "--data", keys)


def look_for_the_unseen(folder):
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() in BINARY:
            continue
        if path.stat().st_size > 5_000_000:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        text = FLAGS.sub("", text)
        found = UNSEEN.search(text)
        if found:
            line = text.count("\n", 0, found.start()) + 1
            codes = " ".join(f"U+{ord(letter):04X}" for letter in found.group()[:8])
            raise Refused(f"{path.relative_to(folder)}, line {line}: letters that nobody can see ({codes})")


def draw(name, about, folder, out):
    """Makes new pictures out of those that a plugin has for its page, so that nothing but the
    picture itself is left of a file."""
    from PIL import Image

    found = []
    for number, picture in enumerate(about.get("picture", []), start=1):
        path, target = folder / picture["file"], out / f"{name}-{number}.webp"
        if not path.is_file() or not path.resolve().is_relative_to(folder.resolve()):
            raise Refused(f"there is no {picture['file']}")
        if path.stat().st_size > 10_000_000:
            raise Refused(f"{picture['file']}: a picture can have up to 10 MB")
        try:
            with Image.open(path, formats=["PNG", "JPEG", "WEBP", "AVIF"]) as image:
                if image.width * image.height > 40_000_000:
                    raise Refused(f"{picture['file']}: a picture can have up to 40 megapixels")
                image = image.convert("RGBA" if image.has_transparency_data else "RGB")
                image.thumbnail((1600, 1600))
                # Windows and letters stay sharp like that, and are often smaller as well.
                image.save(target, lossless=True, method=6)
                if target.stat().st_size > 300_000:
                    image.save(target, quality=90, method=6)
        except OSError as error:
            raise Refused(f"{picture['file']}: this is no picture that can be opened") from error
        found.append({"file": target.name, "width": image.width, "height": image.height,
                      "about": picture["about"]})
    return found


def palettes(about, folder):
    """The colours that a plugin brings, so that people can see them."""
    found = []
    for look in about.get("colours", []):
        parts = tomllib.loads((folder / look["file"]).read_text(encoding="utf-8"))
        times = {time: [parts[time][part] for part in ("sheet", "ink", "line")] for time in ("light", "dark")}
        if not all(re.fullmatch("#[0-9A-Fa-f]{6}", colour) for time in times.values() for colour in time):
            raise Refused(f"{look['file']}: there is something in it that is no colour")
        found.append({"label": look["label"], **times})
    return found


def unreadable(folder):
    """Files in the source that are no pictures, sounds or fonts, and that nobody can read."""
    found = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or ".git" in path.parts or path.suffix.lower() in MEDIA:
            continue
        try:
            path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            found.append(re.sub(r"[^A-Za-z0-9._/-]", "?", path.relative_to(folder).as_posix())[-80:])
    return found[:20]


def is_pinned(folder, whole):
    """Whether the source says exactly what else goes into the plugin."""
    place = folder
    while True:
        if any((place / name).is_file() for name in PINS):
            return True
        wanted = place / "requirements.txt"
        if wanted.is_file():
            lines = [line.split("#")[0].strip() for line in wanted.read_text(encoding="utf-8").splitlines()]
            return all("==" in line for line in lines if line)
        if place == whole:
            return False
        place = place.parent


def weaknesses(folder, whole):
    """Known weaknesses of whatever goes into the plugin, by osv-scanner."""
    scanner = shutil.which("osv-scanner")
    if not scanner:
        print("::warning::osv-scanner is not there, so nobody has looked for known weaknesses")
        return []
    # Something else in the same repository is not the plugin's fault.
    place = folder
    while place != whole and not any((place / name).is_file() for name in [*PINS, "requirements.txt"]):
        place = place.parent
    found = subprocess.run([scanner, "scan", "source", "--format", "json", str(place)],
                           encoding="utf-8", capture_output=True, check=False)
    if found.returncode not in (0, 1, 128):
        # 128 is its way to say that nothing here depends on anything.
        raise Refused(f"nobody could look for known weaknesses: {found.stderr.strip()[-300:]}")
    results = json.loads(found.stdout or "{}").get("results") or []
    names = {group["ids"][0] for result in results for package in result.get("packages", [])
             for group in package.get("groups", []) if float(group.get("max_severity") or 0) >= 7}
    return sorted(names)


def details(package):
    """What LANlah says about a package: its hash and its size."""
    said = run(LANLAH, "plugin", "check", package, capture_output=True).stdout
    found = re.search(r"^hash +([0-9a-f]{64})$", said, re.MULTILINE)
    return found.group(1)


def attempt(name, out):
    package = out / f"{name}.lanlah"
    plugin = request(name)
    with tempfile.TemporaryDirectory() as place:
        whole = Path(place) / "source"
        folder, commit = fetch(plugin, whole)
        about = manifest(folder)
        if about.get("id") != name:
            raise Refused(f"plugin.toml says that it is called `{about.get('id')}`, and not `{name}`")
        look_for_the_unseen(folder)
        licences = [path for path in [*folder.iterdir(), *whole.iterdir()]
                    if path.name.upper().startswith(("LICEN", "COPYING"))]
        if not licences:
            raise Refused("there is no file with the licence. Put one next to plugin.toml or at the top of the "
                          "repository, and call it LICENSE")
        tried = subprocess.run([LANLAH, "plugin", "try", "json", str(package)],
                               encoding="utf-8", capture_output=True, check=False)
        try:
            trial = json.loads(tried.stdout[:tried.stdout.rindex("}") + 1])
        except ValueError as error:
            raise Refused(f"it could not be tried: {tried.stdout.strip() or tried.stderr.strip()}") from error
        if trial["faults"]:
            raise Refused("; ".join(trial["faults"]))
        code = has_code(about)
        site = {"github.com": "tree", "gitlab.com": "-/tree", "codeberg.org": "src/commit"}
        tree = site[plugin["source"].split("/")[2]]
        inside = "" if plugin.get("folder", ".") == "." else "/" + plugin["folder"]
        trial.pop("log", None)
        entry = {
            "id": name,
            "version": about["version"],
            "name": about["name"],
            "about": about["about"],
            "icon": about.get("icon"),
            "author": about["author"],
            "license": about["license"],
            "source": f"{plugin['source']}/{tree}/{commit}{inside}",
            "commit": commit,
            "size": package.stat().st_size,
            "hash": details(package),
            "needs": sorted(about.get("needs", {})),
            "web": sorted(about.get("web", [])),
            "kinds": [kind for kind in KINDS if about.get(kind)] + (["hears"] if about.get("hears") else []),
            "has-code": code,
            "is-pinned": not code or is_pinned(folder, whole),
            "unreadable": unreadable(folder) if code else [],
            "pictures": draw(name, about, folder, out),
            "palettes": palettes(about, folder),
            "known-weaknesses": weaknesses(folder, whole) if code else [],
            "added": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "checked": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "trial": trial,
        }
        before = HERE / "checked" / f"{name}.json"
        if before.is_file():
            old = json.loads(before.read_text(encoding="utf-8"))
            entry["added"] = old["added"]
            entry["wants-more"] = sorted(set(entry["needs"]) - set(old["needs"]) | set(entry["web"]) - set(old["web"]))
        (out / f"{name}.json").write_text(
            json.dumps(entry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return entry


def scan(out):
    """Looks again for weaknesses in what is listed already. New ones are found every day."""
    if not shutil.which("osv-scanner"):
        sys.exit("osv-scanner is not there")
    found = {}
    for path in sorted((HERE / "checked").glob("*.json")):
        entry = json.loads(path.read_text(encoding="utf-8"))
        if not entry["has-code"] or not (HERE / "plugins" / path.name.replace(".json", ".toml")).is_file():
            continue
        try:
            plugin = request(path.stem)
            with tempfile.TemporaryDirectory() as place:
                whole = Path(place) / "source"
                clone(plugin, whole, "--no-checkout")
                go_to(whole, entry["commit"])
                found[path.stem] = weaknesses(whole / plugin.get("folder", "."), whole)
        except (Refused, OSError, subprocess.SubprocessError) as error:
            # What was known before stays.
            print(f"::warning::{path.stem}: {error}")
    out.write_text(json.dumps(found), encoding="utf-8")


def quote(text):
    """What a plugin says about itself, so that it stays a quote."""
    return "`" + " ".join(str(text).replace("`", "'").split()) + "`"


def tell(name, text):
    """Says it in the log, and on the page of the run."""
    print(text)
    page = os.environ.get("GITHUB_STEP_SUMMARY")
    if page:
        with open(page, "a", encoding="utf-8") as file:
            file.write(f"### {name}\n\n{text}\n\n")


def hand_on(why):
    """Gives the reason to whoever answers."""
    outputs = os.environ.get("GITHUB_OUTPUT")
    if outputs:
        with open(outputs, "a", encoding="utf-8") as file:
            file.write(f"why={' '.join(str(why).split())[:500]}\n")


def report(entry, plugin):
    from rate import rate

    rating = rate(entry, plugin)
    lines = [f"**{rating['points']} of 10 points for safety**, version {entry['version']}, "
             f"{entry['size'] / 1000:.0f} KB"]
    if entry["has-code"]:
        lines[0] += f", {entry['trial']['memory'] / 1e6:.1f} MB of memory, ready after {entry['trial']['start']} ms"
    lines.append("")
    lines += [f"- {part['points']} of {part['most']}: {part['why']['en']}" for part in rating["reasons"]]
    if entry.get("wants-more"):
        lines += ["", f"It wants more than the version before: {', '.join(map(quote, entry['wants-more']))}"]
    if entry["trial"]["deeds"]:
        lines += ["", "While it was tried:", ""]
        lines += [f"- {quote(deed)}" for deed in entry["trial"]["deeds"][:20]]
    lines += ["", f"[This is the source of it]({entry['source']}), at the commit `{entry['commit']}`."]
    return "\n".join(lines)


def main():
    if sys.argv[1] == "scan":
        return scan(Path(sys.argv[2]))
    what, name, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    try:
        if what == "build":
            build(name, out)
        else:
            entry = attempt(name, out)
            tell(name, report(entry, request(name)))
    except Refused as why:
        out.mkdir(parents=True, exist_ok=True)
        tell(name, f"This cannot be added yet: {why}")
        hand_on(why)
        print(f"::error::{name}: {' '.join(str(why).split())}")
        sys.exit(1)
    except subprocess.CalledProcessError as error:
        tell(name, f"This cannot be added yet: `{' '.join(map(str, error.cmd))}` has failed. The log says why.")
        sys.exit(1)


if __name__ == "__main__":
    main()
