"""How safe a plugin is, from 0 to 10, with a reason for every part.

Whoever does not believe a rating can work it out again: everything that goes into it stands in
`checked/`, and this file is all there is to it.
"""

import datetime

# What somebody can do with what a plugin gets to know.
PRIVATE = {"read", "files", "change-sent", "change-shown"}
PERSONAL = {"people", "chats", "voice", "shows", "own-voice", "settings"}
# Whoever does not trust this one has no use for a plugin.
LANLAH = "https://github.com/Alyaqdhans/LANlah"
# How long a plugin has to be there without a report that was true.
PROBATION = datetime.timedelta(days=30)


def words(english, arabic):
    return {"en": english, "ar": arabic}


def harm(entry):
    """What it could do at worst, whatever it really does."""
    needs, kinds, web = set(entry["needs"]), set(entry["kinds"]), entry["web"]
    if not entry["has-code"]:
        if "language" in kinds:
            return 3, words("Nothing in it runs. Its words could mislead somebody at worst.",
                            "لا شيء فيها يعمل. في أسوأ الأحوال قد تضلّل كلماتها أحدًا.")
        return 4, words("Nothing in it runs. It only changes how LANlah looks or sounds.",
                        "لا شيء فيها يعمل. تغيّر مظهر LANlah أو أصواته فقط.")
    if "web" in needs:
        servers = "، ".join(web), ", ".join(web)
        if needs & PRIVATE:
            return 0, words(f"It can see what is written and talks to {servers[1]}, so it could give your messages away.",
                            f"ترى ما يُكتب وتتواصل مع {servers[0]}، فقد تُسرّب رسائلك.")
        if needs & PERSONAL:
            return 1, words(f"It knows something about you and talks to {servers[1]}, so it could pass that on.",
                            f"تعرف شيئًا عنك وتتواصل مع {servers[0]}، فقد تنقل ذلك.")
        return 3, words(f"It talks to {servers[1]}, but knows nothing about you.",
                        f"تتواصل مع {servers[0]}، لكنها لا تعرف شيئًا عنك.")
    if "settings" in needs:
        return 1, words("It can change every setting.", "تستطيع تغيير كل الإعدادات.")
    if "groups" in needs:
        return 1, words("It can change your groups and who is in them.",
                        "تستطيع تغيير مجموعاتك ومن فيها.")
    if "write" in needs and needs & PRIVATE:
        return 1, words("It can see what is written and write as you, so it could show your messages to others.",
                        "ترى ما يُكتب وتكتب باسمك، فقد تعرض رسائلك على غيرك.")
    if "write" in needs:
        return 2, words("It can write as you, but does not see what others write.",
                        "تستطيع الكتابة باسمك، لكنها لا ترى ما يكتبه الآخرون.")
    if needs & PRIVATE:
        return 2, words("It can see what is written, but has no way to pass that on.",
                        "ترى ما يُكتب، لكن لا سبيل لها إلى نقله.")
    if "own-voice" in needs:
        return 3, words("It works on your voice in a closed box, and has no way to pass it on.",
                        "تعالج صوتك داخل صندوق مغلق، ولا سبيل لها إلى نقله.")
    if needs & PERSONAL:
        return 3, words("It sees who is around, but has no way to pass that on.",
                        "ترى من هو موجود، لكن لا سبيل لها إلى نقل ذلك.")
    if needs:
        return 3, words("It can only bother you, for example with notifications.",
                        "أقصى ما تفعله أن تزعجك، بالإشعارات مثلًا.")
    return 4, words("It does not need anything from you.", "لا تحتاج إلى شيء منك.")


def source(entry):
    """Whether everybody can see what is in it."""
    if not entry["has-code"]:
        return 2, words("Everything in it can be looked at.", "يمكن الاطلاع على كل ما فيها.")
    if entry["known-weaknesses"]:
        some = ", ".join(entry["known-weaknesses"][:3])
        return 1, words(f"GitHub has built it from its public source, but it uses something with known weaknesses: {some}",
                        f"بناها GitHub من شيفرتها المنشورة، لكنها تستخدم ما فيه ثغرات معروفة: {some}")
    if entry["unreadable"]:
        some = ", ".join(entry["unreadable"][:3])
        return 1, words(f"GitHub has built it from its public source, but there is something in it that nobody can read: {some}",
                        f"بناها GitHub من شيفرتها المنشورة، لكن فيها ما لا يستطيع أحد قراءته: {some}")
    if not entry["is-pinned"]:
        return 1, words("GitHub has built it from its public source, but the source does not say exactly what else goes into it.",
                        "بناها GitHub من شيفرتها المنشورة، لكن الشيفرة لا تحدد بدقة ما يدخل فيها غيرها.")
    return 2, words("GitHub has built it from exactly the source that everybody can read.",
                    "بناها GitHub من الشيفرة نفسها التي يستطيع الجميع قراءتها.")


def behaviour(entry):
    """Whether it has done only what it says. What fails here is not in the list at all."""
    unused = entry["trial"]["unused"]
    if unused:
        names = ", ".join(unused)
        return 1, words(f"It asks for more than it has used while it was tried: {names}",
                        f"تطلب أكثر مما استخدمته عند تجربتها: {names}")
    if not entry["has-code"]:
        return 2, words("It has been tried, and nothing went wrong.", "جُرّبت ولم يحدث أي خطأ.")
    return 2, words("It has done only what it says while it was tried.",
                    "لم تفعل عند تجربتها إلا ما تقوله.")


def reading(entry, plugin):
    """Whether a person has read exactly this source."""
    if plugin["source"] == LANLAH:
        return 1, words("It comes from LANlah itself, like the program that you are using.",
                        "تأتي من LANlah نفسه، كالبرنامج الذي تستخدمه.")
    if plugin.get("read", {}).get(entry["version"]) == entry["commit"]:
        return 1, words("A person has read this version.", "قرأ شخص شيفرة هذا الإصدار.")
    return 0, words("Nobody has read this version yet.", "لم يقرأ أحد شيفرة هذا الإصدار بعد.")


def age(entry, now):
    """Whether it has been there for a while and nothing has happened."""
    if now - datetime.datetime.fromisoformat(entry["added"]) >= PROBATION:
        return 1, words("It has been in the list for more than a month, and no report about it was true.",
                        "في القائمة منذ أكثر من شهر، ولم يصحّ أي بلاغ عنها.")
    return 0, words("It is new in the list.", "جديدة في القائمة.")


def rate(entry, plugin, now=None):
    """The points of a plugin and where they come from."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    parts = [(harm(entry), 4), (source(entry), 2), (behaviour(entry), 2),
             (reading(entry, plugin), 1), (age(entry, now), 1)]
    reasons = [{"points": points, "most": most, "why": why} for (points, why), most in parts]
    return {"points": sum(reason["points"] for reason in reasons), "reasons": reasons}
