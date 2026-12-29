import contextlib
import io
import json
import sys
import tempfile
import unittest
import unittest.mock
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import ask
import check
import index
import publish
import rate
import which

NOW = datetime(2027, 1, 31, tzinfo=timezone.utc)


def entry(needs=(), web=(), kinds=("command",), **more):
    return {"needs": list(needs), "web": list(web), "kinds": list(kinds), "has-code": True, "is-pinned": True,
            "known-weaknesses": [], "unreadable": [], "version": "1.0.0", "commit": "a" * 40, "trial": {"unused": []},
            "added": (NOW - timedelta(days=40)).isoformat(), **more}


def points(**what):
    return rate.rate(entry(**what), {"source": "https://github.com/you/dice", "read": {"1.0.0": "a" * 40}}, NOW)["points"]


class Rating(unittest.TestCase):
    def test_what_can_do_less_harm_is_safer(self):
        order = [
            points(kinds=["colours"], **{"has-code": False}),
            points(needs=["notify"]),
            points(needs=["write"]),
            points(needs=["read", "write"]),
            points(needs=["read", "web"], web=["example.org"]),
        ]
        self.assertEqual(order, [10, 9, 8, 7, 6])
        self.assertEqual(points(), 10)
        # Words can mislead somebody, and settings can change anything.
        self.assertEqual(points(kinds=["language"], **{"has-code": False}), 9)
        self.assertEqual(points(needs=["settings"]), 7)

    def test_every_point_has_a_reason(self):
        plugin = entry(needs=["read", "web"], web=["a.example", "b.example"], added=NOW.isoformat(),
                       trial={"unused": ["web"]}, **{"known-weaknesses": ["GHSA-1"]})
        rating = rate.rate(plugin, {"source": "https://github.com/you/dice"}, NOW)
        self.assertEqual([part["points"] for part in rating["reasons"]], [0, 1, 1, 0, 0])
        self.assertEqual(sum(part["most"] for part in rating["reasons"]), 10)
        for part in rating["reasons"]:
            self.assertTrue(part["why"]["en"] and part["why"]["ar"])
        self.assertIn("a.example, b.example", rating["reasons"][0]["why"]["en"])


    def test_only_what_somebody_has_read_counts_as_read(self):
        plugin = {"source": "https://github.com/you/dice", "read": {"1.0.0": "b" * 40}}
        # Somebody has changed the source after it was read, but not its version.
        self.assertEqual(rate.reading(entry(), plugin)[0], 0)
        self.assertEqual(rate.reading(entry(commit="b" * 40), plugin)[0], 1)
        self.assertEqual(rate.reading(entry(), {"source": rate.LANLAH})[0], 1)
        self.assertEqual(rate.reading(entry(), {"source": rate.LANLAH + "-x"})[0], 0)


class Finding(unittest.TestCase):
    def why(self, now, version, read=(), **known):
        plugin = {"source": "https://github.com/you/dice", "read": dict.fromkeys(read, "c" * 40)}
        known = {"commit": "a", "version": "1.0.0", **known}
        return which.why_look(plugin, known, lambda _: now, lambda _: version)

    def test_somebody_looks_when_there_is_something_new(self):
        self.assertEqual(which.why_look({}, None), "it is new")
        self.assertIsNone(self.why("a", "9.9.9"))
        self.assertIsNone(self.why("b", "1.0.0"))
        self.assertIsNone(self.why("b", "0.9.0"))
        self.assertEqual(self.why("b", "1.0.1"), "1.0.1 comes after 1.0.0")

    def test_what_wants_more_waits_until_somebody_has_read_it(self):
        waits = {"version": "1.1.0", "commit": "b"}
        self.assertIsNone(self.why("b", "1.1.0", waits=waits))
        self.assertIsNone(self.why("c", "1.1.0", waits=waits))
        self.assertEqual(self.why("c", "1.2.0", waits=waits), "1.2.0 comes after 1.1.0")
        self.assertEqual(self.why("c", "1.1.0", read=["1.1.0"], waits=waits), "somebody has read 1.1.0")


class Looking(unittest.TestCase):
    def look(self, text, name="plugin.js"):
        with tempfile.TemporaryDirectory() as place:
            (Path(place) / name).write_text(text, encoding="utf-8")
            check.look_for_the_unseen(Path(place))

    def test_nobody_hides_anything(self):
        for odd in ["let a = '\u202e'", "x\u200b\u200b\u200b\u200by", "a" + "\ufe01\ufe02\ufe03" * 5 + "b",
                    "\U000e0041\U000e0042"]:
            with self.assertRaises(check.Refused):
                self.look(odd)
        # Arabic, Persian and emoji need some of those.
        self.look("أهلًا \u200fRNNoise\u200e می\u200cخواهم 👨\u200d👩\u200d👧 ❤\ufe0f")
        self.look("🏴\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f")
        self.look("\u202e", "picture.png")

    def test_what_nobody_can_read_is_named(self):
        with tempfile.TemporaryDirectory() as place:
            for name, data in [("model.bin", b"\xff\xfe\x00"), ("icon.png", b"\x89PNG"), ("a b`.rs", b"\xc3"),
                               ("plugin.rs", "// أهلًا".encode())]:
                (Path(place) / name).write_bytes(data)
            self.assertEqual(check.unreadable(Path(place)), ["a?b?.rs", "model.bin"])
        self.assertEqual(rate.source(entry(unreadable=["model.bin"]))[0], 1)

    def test_pictures_are_drawn_anew(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not here")
        with tempfile.TemporaryDirectory() as place:
            folder, out = Path(place) / "source", Path(place) / "out"
            (folder / "pictures").mkdir(parents=True)
            out.mkdir()
            Image.new("RGB", (3200, 1000), "#e98b55").save(folder / "pictures/a.png")
            about = {"picture": [{"file": "pictures/a.png", "about": "Copper"}]}
            self.assertEqual(check.draw("dice", about, folder, out),
                             [{"file": "dice-1.webp", "width": 1600, "height": 500, "about": "Copper"}])
            with Image.open(out / "dice-1.webp") as drawn:
                self.assertEqual((drawn.format, drawn.size), ("WEBP", (1600, 500)))
            (folder / "bad.png").write_bytes(b"\x89PNG something else")
            for odd in ["bad.png", "none.png", "../out/dice-1.webp"]:
                with self.assertRaises(check.Refused, msg=odd):
                    check.draw("dice", {"picture": [{"file": odd, "about": "x"}]}, folder, out)

    def test_only_colours_are_colours(self):
        with tempfile.TemporaryDirectory() as place:
            path, about = Path(place) / "sea.toml", {"colours": [{"label": "Sea", "file": "sea.toml"}]}
            text = '[light]\nsheet = "#ffffff"\nink = "#000000"\nline = "#0F6A70"\n'
            path.write_text(text + text.replace("light", "dark"), encoding="utf-8")
            self.assertEqual(check.palettes(about, Path(place))[0]["light"], ["#ffffff", "#000000", "#0F6A70"])
            path.write_text((text + text.replace("light", "dark")).replace("#000000", "red;x"), encoding="utf-8")
            with self.assertRaises(check.Refused):
                check.palettes(about, Path(place))

    def test_what_a_plugin_says_stays_a_quote(self):
        self.assertEqual(check.quote("sent `x`\n\n![](https://bad.example) @you"), "`sent 'x' ![](https://bad.example) @you`")

    def test_versions_are_compared_by_their_numbers(self):
        self.assertGreater(which.numbers("1.10.0"), which.numbers("1.9.9"))
        for odd in ["1.0", "1.0.0-rc", None, "a.b.c", "١.٠.٠"]:
            self.assertLess(which.numbers(odd), which.numbers("0.0.0"))


class Asking(unittest.TestCase):
    def form(self, source, folder="_No response_"):
        return f"### Source\r\n\r\n{source}\r\n\r\n### Folder\r\n\r\n{folder}\r\n"

    def test_addresses_are_understood_however_they_are_copied(self):
        plain = ("https://github.com/you/dice", ".", None)
        for source in ["https://github.com/you/dice", "https://github.com/you/dice/", "https://github.com/you/dice.git",
                       "github.com/you/dice", "http://www.github.com/you/dice"]:
            self.assertEqual(ask.understand(self.form(source)), plain)
        deep = ask.understand(self.form("https://github.com/you/all/tree/main/plugins/dice"))
        self.assertEqual(deep, ("https://github.com/you/all", "plugins/dice", "main"))
        self.assertEqual(ask.understand(self.form("https://codeberg.org/you/dice", "/a/b/")),
                         ("https://codeberg.org/you/dice", "a/b", None))
        for source, folder in [("", ""), ("git@github.com:you/dice", ""), ("https://example.org/you/dice", ""),
                               ("https://github.com/you/dice", "../other"), ("https://github.com/you", ""),
                               ("https://github.com/you/dice;rm -rf /", "$(id)")]:
            with self.assertRaises(check.Refused, msg=f"{source} {folder}"):
                ask.understand(self.form(source, folder))


class Weaknesses(unittest.TestCase):
    def test_only_what_belongs_to_the_plugin_is_scanned(self):
        with tempfile.TemporaryDirectory() as place:
            whole = Path(place)
            for path in ["Cargo.lock", "dice/plugin.toml", "bot/requirements.txt", "bot/plugin.toml"]:
                (whole / path).parent.mkdir(exist_ok=True)
                (whole / path).touch()
            said = unittest.mock.Mock(returncode=1, stdout=json.dumps({"results": [{"packages": [{"groups": [
                {"ids": ["B"], "max_severity": "9.8"}, {"ids": ["A"], "max_severity": "7.0"},
                {"ids": ["C"], "max_severity": "3.1"}, {"ids": ["D"], "max_severity": ""}]}]}]}))
            with unittest.mock.patch("shutil.which", return_value="osv-scanner"), \
                    unittest.mock.patch("subprocess.run", return_value=said) as run:
                self.assertEqual(check.weaknesses(whole / "dice", whole), ["A", "B"])
                self.assertEqual(run.call_args.args[0][-1], str(whole))
                check.weaknesses(whole / "bot", whole)
                self.assertEqual(run.call_args.args[0][-1], str(whole / "bot"))


class Answering(unittest.TestCase):
    def answer(self, **why):
        about = {"CHANGE": "", "RUN": "https://example.org/run", **why}
        with unittest.mock.patch.dict("os.environ", about), tempfile.TemporaryDirectory() as place, \
                contextlib.redirect_stdout(io.StringIO()) as said:
            publish.answer("dice", place)
        return said.getvalue()

    def test_the_answer_says_why(self):
        self.assertIn("`dice` does not work here yet. [This page](https://example.org/run) says why.", self.answer())
        # A plugin has a say in some of the reasons, so they stay quotes.
        said = self.answer(WHY="there is no `x`\n![](https://bad.example)")
        self.assertIn("`dice` cannot be added yet: `there is no 'x' ![](https://bad.example)`\n", said)

    def test_a_reason_is_one_line(self):
        with tempfile.TemporaryDirectory() as place:
            outputs = Path(place) / "outputs"
            with unittest.mock.patch.dict("os.environ", {"GITHUB_OUTPUT": str(outputs)}):
                check.hand_on(check.Refused("one\r\nsum=2\u2028three"))
            self.assertEqual(outputs.read_text(encoding="utf-8"), "why=one sum=2 three\n")


class Listing(unittest.TestCase):
    def look_at(self, made):
        self.assertEqual(made["format"], 1)
        for offer in made["plugins"]:
            self.assertEqual(offer["rating"]["points"], sum(part["points"] for part in offer["rating"]["reasons"]))
            self.assertTrue(offer["file"].endswith(f"/{offer['id']}-{offer['version']}/{offer['id']}.lanlah"))
        json.dumps(made)

    def test_the_list_has_everything_that_lanlah_reads(self):
        self.look_at(index.index({"dice": 3}))

    def test_a_plugin_is_in_the_list_until_somebody_takes_it_out(self):
        whole = entry(id="dice", name="Dice", about="Rolls", icon="dices", author="You", license="MIT", size=1,
                      hash="0" * 64, source="https://github.com/you/dice/tree/" + "a" * 40, issue=7, palettes=[],
                      pictures=[{"file": "dice-1.webp", "width": 9, "height": 9, "about": "Dice"}],
                      versions=[{"version": version, "checked": NOW.isoformat(), "size": 1, "source": ""}
                                for version in ("1.0.0", "0.9.0")])
        with tempfile.TemporaryDirectory() as place, unittest.mock.patch.object(index, "HERE", Path(place)):
            for folder in ["checked", "plugins"]:
                (Path(place) / folder).mkdir()
            harm = '[[plugin]]\nid = "bad"\nwhy = { en = "It is bad", ar = "ضارة" }\n'
            (Path(place) / "harmful.toml").write_text(harm, encoding="utf-8")
            (Path(place) / "checked/dice.json").write_text(json.dumps(whole), encoding="utf-8")
            self.assertEqual(index.index()["plugins"], [])
            (Path(place) / "plugins/dice.toml").write_text('source = "https://github.com/you/dice"\n', encoding="utf-8")
            made = index.index({"dice": 3})
            self.look_at(made)
            self.assertEqual([made["plugins"][0][key] for key in ["id", "stars", "talk"]], ["dice", 3, 7])
            self.assertTrue(made["plugins"][0]["pictures"][0]["file"].endswith("/dice-1.0.0/dice-1.webp"))
            self.assertTrue(made["plugins"][0]["versions"][1]["file"].endswith("/dice-0.9.0/dice.lanlah"))
            self.assertEqual(made["harmful"], [{"plugin": "bad", "versions": [], "why": {"en": "It is bad", "ar": "ضارة"}}])


if __name__ == "__main__":
    unittest.main()
