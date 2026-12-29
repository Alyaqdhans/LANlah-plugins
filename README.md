<div align="center">

<img src="https://raw.githubusercontent.com/Alyaqdhans/LANlah/main/assets/icon/lanlah-256.png" width="96" alt="The icon of LANlah">

# Plugins for LANlah

**Made by anybody, built in the open, rated by what they could do.**

[![Plugins](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Falyaqdhans.github.io%2FLANlah-plugins%2Findex.json&query=%24.plugins.length&label=plugins&style=flat-square&labelColor=182120&color=9f4417)](https://alyaqdhans.github.io/LANlah/plugins/)
[![List](https://img.shields.io/github/actions/workflow/status/Alyaqdhans/LANlah-plugins/publish.yml?branch=main&style=flat-square&label=list&labelColor=182120&logo=githubactions&logoColor=white)](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml)
[![Last change](https://img.shields.io/github/last-commit/Alyaqdhans/LANlah-plugins?style=flat-square&label=last%20change&labelColor=182120&color=9f4417)](https://github.com/Alyaqdhans/LANlah-plugins/commits/main)
[![Signed](https://img.shields.io/badge/signed-Ed25519-9f4417?style=flat-square&labelColor=182120)](#can-i-check-that-myself)
[![License](https://img.shields.io/github/license/Alyaqdhans/LANlah-plugins?style=flat-square&labelColor=182120&color=9f4417&logo=gnu&logoColor=white)](LICENSE)

[**Look at them**](https://alyaqdhans.github.io/LANlah/plugins/) ·
[**Add yours**](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml) ·
[How to make one](https://alyaqdhans.github.io/LANlah/make/your-first-plugin/) ·
[Report one](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml) ·
[العربية](README.ar.md)

</div>

[LANlah](https://github.com/Alyaqdhans/LANlah) is chat, voices, screens and files between computers in the same network, without a server. This is the list of plugins that it offers under *Settings, Plugins, Find plugins*.

## Add yours

1. Put its source into a public repository on GitHub, GitLab or Codeberg, together with a licence.
2. Run `lanlah plugin try .` in its folder. It tells you what this list will say.
3. [Fill in the form](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml). All it needs is the address.

The rest happens by itself, and the answer comes right below your form:

```mermaid
flowchart LR
    form([Your address]) --> build[Built from exactly<br>that commit]
    build --> try[Tried in the sandbox<br>of LANlah]
    try --> rate[Rated from 0 to 10]
    rate --> read[Read by a person]
    read --> sign([Signed and listed])
```

You never send a finished file. GitHub makes it from the source that everybody can read, so nobody has to believe that the two belong together.

**Pictures** make it easier to understand. Name up to six of them with `[[picture]]` in `plugin.toml`, and they stand on its page on the website. The colours of a look are shown there by themselves.

**New versions** need nothing at all: raise `version` in `plugin.toml` and push. The list looks for them every six hours. Only a version that wants more than the one before waits until a person has read it.

**What does not come in:** plugins without a licence, plugins that do something they do not say, letters that nobody can see in the source, names and icons that pretend to be somebody else, and whatever is made to hurt people.

## How safe is a plugin?

Every plugin gets up to ten points, and every point has a reason that LANlah and the website show.

| | Points | What counts |
|---|---|---|
| **What it could do at worst** | 0 to 4 | Four if it needs nothing. None if it sees messages and talks to servers. What it promises does not matter here, only what it is allowed to do. |
| **Where it comes from** | 0 to 2 | GitHub builds all of them from their source. The second point is for sources that say exactly what else goes in, have nothing in them that nobody can read, and use nothing with known weaknesses. |
| **What it does when it is tried** | 0 to 2 | LANlah presses its buttons, sends it voices and messages, and writes down what it does. One point is lost if it asks for more than it uses. |
| **Whether somebody has read it** | 0 or 1 | A person has read the source of exactly this version, or it comes from LANlah itself. |
| **How long it has been here** | 0 or 1 | More than 30 days, without a report that was true. |

A rating is no promise. A plugin that needs little cannot do much harm, and that is what most of the points are about. Whatever it wants, LANlah asks you first, and you can take it back at any time.

**Hearts and thumbs are something else.** Every plugin has an issue of its own where people say what they think of it. The number of 👍 is shown next to it, and never changes how safe it is.

## Something is wrong with one

[Report it](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml). If it harms people, please do that [in private](https://github.com/Alyaqdhans/LANlah-plugins/security/advisories/new).

Whatever turns out to be harmful goes into [`harmful.toml`](harmful.toml). LANlah then stops it wherever it is, says why, and tells people nearby who are not on the internet.

## Can I check that myself?

Yes, all of it. This needs [Python](https://www.python.org) 3.11 or later and LANlah 0.8.0 or later:

```sh
pip install -r tools/requirements.txt    # opens the pictures of plugins
python tools/check.py build dice out     # build it from its source
python tools/check.py try dice out       # try it, and rate it (looks for weaknesses with osv-scanner, if it is there)
python -m unittest discover -s tests     # the tests of these tools
```

- [`tools/rate.py`](tools/rate.py) is all there is to the rating, and [`checked/`](checked) has everything that goes into it.
- Files are signed with the key of this list, which only one step on GitHub can use. LANlah refuses everything else that claims to come from here.
- GitHub also confirms where a file was made: `gh attestation verify dice.lanlah --repo Alyaqdhans/LANlah-plugins`

<details>
<summary><b>What is where</b></summary>

| | |
|---|---|
| `plugins/` | One small file for every plugin: where its source is, and which versions somebody has read |
| `checked/` | What came of building and trying it. Written by GitHub |
| `harmful.toml` | What nobody should have |
| `tools/` | Everything that happens here, in plain Python |
| [`index.json`](https://alyaqdhans.github.io/LANlah-plugins/index.json) | The finished list, for LANlah, for the website and for you |

</details>

<details>
<summary><b>For whoever keeps this list</b></summary>

- **A new plugin:** read its source at the commit that stands in `plugins/NAME.toml`, take the `#` away from the lines with `[read]`, and merge. What gets built is exactly this commit, even if somebody has changed the source since then.
- **A version that wants more** has an issue with the label `wants-more`. Read what has changed, copy the lines from the issue, and it comes with the next run.
- **Looking again:** [run the workflow](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml) with the names of the plugins.
- **A report that is true:** write it into `harmful.toml` if nobody should have the plugin any more. If it is only broken, add `rests = { en = "why", ar = "لماذا" }` to its file. It stays in the list, but nobody can add it until that line is gone.
- **Taking one out:** delete `plugins/NAME.toml`. Whoever has it keeps it.
- **The key** is the secret `LIST_KEY` of the environment `list`, which only `main` can use. A new one needs a new version of LANlah, because its other half is in there.

</details>

## Licence

This list and its tools are free software under the [GPL, version 3 or later](LICENSE). Every plugin has a licence of its own, which stands next to it.
