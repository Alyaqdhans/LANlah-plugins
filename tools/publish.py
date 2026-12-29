"""Signs what has passed, releases it, and answers those who have asked.

    python tools/publish.py sign NAME CHECKED SIGNED KEYS   sign the package in CHECKED
    python tools/publish.py release NAME SIGNED             make a release for it
    python tools/publish.py weaknesses FILE                 write down what `check.py scan` has found
    python tools/publish.py stars FILE                      count how many people like which plugin
    python tools/publish.py answer NAME OUT                 say how looking at a plugin has ended

What is known about a plugin is in checked/NAME.json. Only this file changes it.
"""

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from check import HERE, LANLAH, quote, report, request

LIST = "https://github.com/Alyaqdhans/LANlah-plugins"
SITE = "https://alyaqdhans.github.io/LANlah"


def gh(*command, **options):
    done = subprocess.run(["gh", *command], check=True, encoding="utf-8", capture_output=True, **options)
    return done.stdout.strip()


def load(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def save(path, what):
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(what, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def record(name):
    return HERE / "checked" / f"{name}.json"


def sign(name, checked, signed, keys):
    """Signs a plugin, unless it wants more than the version before: then a person has to have read
    exactly this source. Until then everybody keeps the version that they have."""
    entry, before, known = load(Path(checked) / f"{name}.json"), load(record(name)), request(name)
    is_read = known.get("read", {}).get(entry["version"]) == entry["commit"]
    if entry.get("wants-more") and not is_read:
        waits = {"version": entry["version"], "commit": entry["commit"]}
        save(record(name), {**before, "waits": waits})
        ask_for_reading(entry)
        print(f"{name} {entry['version']} waits for a review")
        return
    Path(signed).mkdir(exist_ok=True)
    package = Path(signed) / f"{name}.lanlah"
    subprocess.run([LANLAH, "plugin", "sign", str(Path(checked) / f"{name}.lanlah"), str(package),
                    "--data", str(keys)], check=True)
    for picture in entry["pictures"]:
        shutil.copy(Path(checked) / picture["file"], signed)
    # Another signature makes another file, but what is in it is the same.
    entry["size"] = package.stat().st_size
    if "issue" in before:
        entry["issue"] = before["issue"]
    this = {key: entry[key] for key in ("version", "checked", "size", "source")}
    others = [one for one in before.get("versions", []) if one["version"] != entry["version"]]
    entry["versions"] = [this, *others]
    save(record(name), entry)


def ask_for_reading(entry):
    more = ", ".join(entry["wants-more"])
    title = f"{entry['id']} {entry['version']} asks for more: {more}"
    if title in gh("issue", "list", "--label", "wants-more", "--json", "title", "--jq", ".[].title").splitlines():
        return
    text = (f"{report(entry, request(entry['id']))}\n\nOnce you've reviewed it, add this to `plugins/{entry['id']}.toml`:\n\n"
            f"```toml\n[read]\n\"{entry['version']}\" = \"{entry['commit']}\"\n```\n")
    gh("issue", "create", "--title", title, "--label", "wants-more", "--body-file", "-", input=text)


def talk_about(entry):
    """The page where people say what they think of a plugin. It is made once."""
    name = entry["name"] if isinstance(entry["name"], str) else entry["name"]["en"]
    text = (f"What do you think of [{name}]({SITE}/plugins/{entry['id']}/)? Give this a 👍 if you like it, and tell "
            f"the author below what could be better. This doesn't change its safety score.\n\n"
            f"Found a problem? Please [report it]({LIST}/issues/new?template=report.yml&plugin={entry['id']}) "
            f"instead.\n")
    address = gh("issue", "create", "--title", entry["id"], "--label", "plugin", "--body-file", "-", input=text)
    return int(address.rsplit("/", 1)[1])


def release(name, signed):
    package = Path(signed) / f"{name}.lanlah"
    if not package.is_file():
        return
    entry = load(record(name))
    files = [str(package), *(str(Path(signed) / picture["file"]) for picture in entry["pictures"])]
    if "issue" not in entry:
        entry["issue"] = talk_about(entry)
        save(record(name), entry)
    tag = f"{name}-{entry['version']}"
    if subprocess.run(["gh", "release", "view", tag], capture_output=True, check=False).returncode:
        gh("release", "create", tag, *files, "--title", tag, "--notes-file", "-", "--latest=false",
           input=report(entry, request(name)))
    else:
        gh("release", "upload", tag, *files, "--clobber")
    print(f"{tag} is out")


def weaknesses(found):
    for name, names in load(Path(found)).items():
        entry = load(record(name))
        # This comes from a place that has read what others have written.
        fine = sorted(name for name in names if re.fullmatch(r"[A-Za-z0-9-]{1,40}", name))
        if entry and entry["known-weaknesses"] != fine:
            save(record(name), {**entry, "known-weaknesses": fine})
            print(f"{name}: {', '.join(fine) or 'no known vulnerabilities anymore'}")


def stars(path):
    """Counts only the thumbs. They say nothing about safety."""
    found = gh("api", "repos/{owner}/{repo}/issues?labels=plugin&state=all&per_page=100", "--paginate",
               "--jq", '.[] | [.title, .reactions["+1"]] | @json')
    counted = dict(json.loads(line) for line in found.splitlines())
    Path(path).write_text(json.dumps(counted), encoding="utf-8")


def answer(name, out):
    entry, change, run = load(Path(out) / f"{name}.json"), os.environ["CHANGE"], os.environ["RUN"]
    if not entry:
        why = os.environ.get("WHY", "")
        print(f"`{name}` can't be added yet: {quote(why)}\n" if why else
              f"`{name}` doesn't work here yet. [The log]({run}) says why.\n")
        print("Once you've fixed that in your repository, close this issue and open it again, and it will be checked "
              "once more. `lanlah plugin try .` finds most problems on your own computer"
              + (f", and [the log]({run}) shows what happened here." if why else "."))
        return
    print(f"Thank you! Here are the results for `{name}`:\n\n{report(entry, request(name))}\n\n"
          f"The next step is a review by a person: {change}. Once it's approved, your plugin is in the list.")


def main():
    what, *rest = sys.argv[1:]
    known = {"sign": sign, "release": release, "weaknesses": weaknesses, "stars": stars, "answer": answer}
    known[what](*rest)


if __name__ == "__main__":
    main()
