<div align="center">

<img src="https://raw.githubusercontent.com/Alyaqdhans/LANlah/main/assets/icon/lanlah-256.png" width="96" alt="LANlah icon">

# Plugins for LANlah

**Anyone can add one. GitHub builds them from source, and a score tells you how safe they are.**

[![Plugins](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Falyaqdhans.github.io%2FLANlah-plugins%2Findex.json&query=%24.plugins.length&label=plugins&style=flat-square&labelColor=182120&color=9f4417)](https://alyaqdhans.github.io/LANlah/plugins/)
[![List](https://img.shields.io/github/actions/workflow/status/Alyaqdhans/LANlah-plugins/publish.yml?branch=main&style=flat-square&label=list&labelColor=182120&logo=githubactions&logoColor=white)](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml)
[![Last change](https://img.shields.io/github/last-commit/Alyaqdhans/LANlah-plugins?style=flat-square&label=last%20change&labelColor=182120&color=9f4417)](https://github.com/Alyaqdhans/LANlah-plugins/commits/main)
[![Signed](https://img.shields.io/badge/signed-Ed25519-9f4417?style=flat-square&labelColor=182120)](#check-it-yourself)
[![License](https://img.shields.io/github/license/Alyaqdhans/LANlah-plugins?style=flat-square&labelColor=182120&color=9f4417&logo=gnu&logoColor=white)](LICENSE)

[**Browse plugins**](https://alyaqdhans.github.io/LANlah/plugins/) ·
[**Add yours**](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml) ·
[Make a plugin](https://alyaqdhans.github.io/LANlah/make/your-first-plugin/) ·
[Report a problem](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml) ·
[العربية](README.ar.md)

</div>

[LANlah](https://github.com/Alyaqdhans/LANlah) is voice, screen sharing, files and chat for computers on the same network, without a server. This repository is its plugin list, the one you see in LANlah under **Settings → Plugins → Find more**.

## Add your plugin

1. Put the source code in a public repository on GitHub, GitLab or Codeberg, and add a licence.
2. Run `lanlah plugin try .` in its folder. It finds most problems on your own computer.
3. [Fill in the form](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml). The address of the repository is all it needs.

The rest is automatic, and the result appears as a comment on your form within minutes:

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#182120","primaryTextColor":"#e6ebe7","primaryBorderColor":"#bf6531","lineColor":"#bf6531","textColor":"#bf6531"}}}%%
flowchart LR
    form(["Your address"]) --> build["Built from<br>that exact commit"]
    build --> try["Tested in the<br>LANlah sandbox"]
    try --> rate["Safety score<br>from 0 to 10"]
    rate --> read["Reviewed<br>by a person"]
    read --> sign(["Signed<br>and listed"])
```

You never upload a finished file. GitHub builds it from the source everyone can read, so nobody has to take your word for what's inside.

**Pictures** show people what your plugin does. Add up to six with `[[picture]]` in `plugin.toml`, and they appear on its page on the website. If your plugin comes with colours, the page shows those automatically.

**New versions** don't need a form. Raise `version` in `plugin.toml` and push, and the list picks it up within six hours. Only a version that asks for more permissions than the last one has to wait for a review.

**What isn't accepted:** plugins without a licence, plugins that do things they don't mention, invisible characters in the source, names or icons that pretend to be someone else, and anything made to harm people.

## How the safety score works

A plugin can get up to ten points. LANlah and the website show the reason for each part.

| | Points | What counts |
|---|---|---|
| **The worst it could do** | 0 to 4 | Four points if it needs no permissions, none if it can read messages and connect to a server. What counts is what it's allowed to do, not what it promises. |
| **Where it comes from** | 0 to 2 | One point because GitHub builds it from source. Another one if the versions of its dependencies are fixed, everything in the source is readable, and none of it has known vulnerabilities. |
| **What it does in the test** | 0 to 2 | LANlah presses its buttons, sends it voice and messages, and records what it does. It loses a point if it asks for permissions it doesn't use. |
| **Code review** | 0 or 1 | Someone has reviewed the source of exactly this version, or it's made by the LANlah project itself. |
| **Time in the list** | 0 or 1 | More than 30 days without a confirmed problem. |

A score isn't a guarantee. But a plugin that needs little can't do much damage, and that's what most of the points are about. Either way, LANlah asks you before a plugin gets any permission, and you can take it back at any time.

**Likes are separate.** Every plugin has its own issue where people say what they think of it. LANlah shows the number of 👍 next to the plugin, but it doesn't change the safety score.

## Report a problem

[Fill in this form](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml). If a plugin harms people, please [report it privately](https://github.com/Alyaqdhans/LANlah-plugins/security/advisories/new) instead.

Harmful plugins go into [`harmful.toml`](harmful.toml). LANlah then stops them on every computer and says why. Computers without internet access hear about it from the others on their network.

## Check it yourself

You can repeat everything that happens here. You need [Python](https://www.python.org) 3.11 or later and LANlah 0.8.0 or later:

```sh
pip install -r tools/requirements.txt    # opens the pictures of plugins
python tools/check.py build dice out     # builds the plugin from source
python tools/check.py try dice out       # tests it and works out its score
python -m unittest discover -s tests     # tests these scripts
```

The third command also looks for known vulnerabilities if you have [osv-scanner](https://github.com/google/osv-scanner) installed.

- [`tools/rate.py`](tools/rate.py) works out the whole score from the facts in [`checked/`](checked).
- Every file is signed with the key of this list. Only one step on GitHub can use that key, and LANlah rejects files that claim to come from here without its signature.
- GitHub also confirms where a file was built: `gh attestation verify dice.lanlah --repo Alyaqdhans/LANlah-plugins`

<details>
<summary><b>What's in this repository</b></summary>

| | |
|---|---|
| `plugins/` | One small file per plugin: where its source code is, and which versions have been reviewed |
| `checked/` | The results of building and testing it, written by GitHub |
| `harmful.toml` | Plugins that nobody should use |
| `tools/` | The Python scripts that do all of this |
| [`index.json`](https://alyaqdhans.github.io/LANlah-plugins/index.json) | The finished list, for LANlah, for the website and for you |

</details>

<details>
<summary><b>For maintainers</b></summary>

- **A new plugin:** review the source at the commit in `plugins/NAME.toml`, uncomment the `[read]` lines and merge. GitHub builds exactly that commit, even if the source has changed in the meantime.
- **A version that asks for more** gets an issue with the label `wants-more`. Review the changes and add the lines from the issue to its file. The next run publishes it.
- **Check a plugin again:** [run the workflow](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml) with its name.
- **A confirmed report:** if nobody should use the plugin anymore, add it to `harmful.toml`. If it's only broken, add `rests = { en = "why", ar = "لماذا" }` to its file. It stays in the list, but nobody can add it until that line is gone.
- **Remove a plugin:** delete `plugins/NAME.toml`. People who already have it keep it.
- **The key** is the secret `LIST_KEY` in the environment `list`, which only `main` can use. Replacing it takes a new version of LANlah, because the public key is built into it.

</details>

## Licence

This list and its tools are free software under the [GPL, version 3 or later](LICENSE). Every plugin has its own licence, which you find on its page.
