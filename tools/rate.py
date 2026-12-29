"""How safe a plugin is, from 0 to 10, with a reason for every part.

Anyone can work out a score again: all the facts it needs are in `checked/`, and this file is the
whole calculation.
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
            return 3, words("It contains no code. The worst it could do is mislead you with a wrong translation.",
                            "لا تحتوي على شيفرة. أسوأ ما قد تفعله أن تضلّلك بترجمة خاطئة.")
        return 4, words("It contains no code. It only changes how LANlah looks or sounds.",
                        "لا تحتوي على شيفرة. تغيّر مظهر LANlah أو أصواته فقط.")
    if "web" in needs:
        servers = "، ".join(web), ", ".join(web)
        if needs & PRIVATE:
            return 0, words(f"It can see messages and connect to {servers[1]}, so it could leak them.",
                            f"ترى الرسائل وتتصل بـ {servers[0]}، فقد تسرّبها.")
        if needs & PERSONAL:
            return 1, words(f"It knows some things about you and can connect to {servers[1]}, so it could pass them on.",
                            f"تعرف بعض الأشياء عنك وتتصل بـ {servers[0]}، فقد تنقلها.")
        return 3, words(f"It connects to {servers[1]}, but knows nothing about you.",
                        f"تتصل بـ {servers[0]}، لكنها لا تعرف شيئًا عنك.")
    if "settings" in needs:
        return 1, words("It can change all your settings.", "تستطيع تغيير كل إعداداتك.")
    if "groups" in needs:
        return 1, words("It can change your groups and their members.",
                        "تستطيع تغيير مجموعاتك وأعضائها.")
    if "write" in needs and needs & PRIVATE:
        return 1, words("It can read messages and write as you, so it could show them to other people.",
                        "تقرأ الرسائل وتكتب باسمك، فقد تعرضها على غيرك.")
    if "write" in needs:
        return 2, words("It can write as you, but can't see what others write.",
                        "تستطيع الكتابة باسمك، لكنها لا ترى ما يكتبه الآخرون.")
    if needs & PRIVATE:
        return 2, words("It can see messages, but has no way to pass them on.",
                        "ترى الرسائل، لكنها لا تملك طريقة لنقلها.")
    if "own-voice" in needs:
        return 3, words("It processes your voice, but has no way to pass it on.",
                        "تعالج صوتك، لكنها لا تملك طريقة لنقله.")
    if needs & PERSONAL:
        return 3, words("It can see who is online, but has no way to pass that on.",
                        "ترى من هو متصل، لكنها لا تملك طريقة لنقل ذلك.")
    if needs:
        return 3, words("The worst it could do is annoy you, with notifications for example.",
                        "أسوأ ما قد تفعله أن تزعجك، بالإشعارات مثلًا.")
    return 4, words("It needs no permissions.", "لا تحتاج إلى أي صلاحية.")


def source(entry):
    """Whether everybody can see what is in it."""
    if not entry["has-code"]:
        return 2, words("You can look at everything it contains.", "يمكنك الاطلاع على كل ما فيها.")
    if entry["known-weaknesses"]:
        some = ", ".join(entry["known-weaknesses"][:3])
        return 1, words(f"GitHub built it from its public source, but it uses something with known vulnerabilities: {some}",
                        f"بناها GitHub من شيفرتها المنشورة، لكنها تستخدم مكونات فيها ثغرات معروفة: {some}")
    if entry["unreadable"]:
        some = ", ".join(entry["unreadable"][:3])
        return 1, words(f"GitHub built it from its public source, but that includes files nobody can read: {some}",
                        f"بناها GitHub من شيفرتها المنشورة، لكن فيها ملفات لا يمكن قراءتها: {some}")
    if not entry["is-pinned"]:
        return 1, words("GitHub built it from its public source, but the exact versions of its dependencies aren't fixed.",
                        "بناها GitHub من شيفرتها المنشورة، لكن إصدارات المكتبات التي تعتمد عليها غير محددة بدقة.")
    return 2, words("GitHub built it from exactly the source code you can read.",
                    "بناها GitHub من الشيفرة نفسها التي يمكنك قراءتها.")


def behaviour(entry):
    """Whether it has done only what it says. What fails here is not in the list at all."""
    unused = entry["trial"]["unused"]
    if unused:
        names = ", ".join(unused)
        return 1, words(f"It asks for permissions that it didn't use when it was tested: {names}",
                        f"تطلب صلاحيات لم تستخدمها أثناء الاختبار: {names}")
    if not entry["has-code"]:
        return 2, words("It was tested, and nothing went wrong.", "اختُبرت ولم يحدث أي خطأ.")
    return 2, words("When it was tested, it used only the permissions it asks for.",
                    "أثناء الاختبار لم تستخدم إلا الصلاحيات التي تطلبها.")


def reading(entry, plugin):
    """Whether a person has read exactly this source."""
    if plugin["source"] == LANLAH:
        return 1, words("It's made by the LANlah project itself.", "من صنع مشروع LANlah نفسه.")
    if plugin.get("read", {}).get(entry["version"]) == entry["commit"]:
        return 1, words("Someone has reviewed the code of this version.", "راجع شخص شيفرة هذا الإصدار.")
    return 0, words("Nobody has reviewed the code of this version yet.", "لم يراجع أحد شيفرة هذا الإصدار بعد.")


def age(entry, now):
    """Whether it has been there for a while and nothing has happened."""
    if now - datetime.datetime.fromisoformat(entry["added"]) >= PROBATION:
        return 1, words("It has been listed for more than a month without a confirmed problem.",
                        "منشورة منذ أكثر من شهر دون أي مشكلة مؤكدة.")
    return 0, words("It's new in the list.", "جديدة في القائمة.")


def rate(entry, plugin, now=None):
    """The points of a plugin and where they come from."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    parts = [(harm(entry), 4), (source(entry), 2), (behaviour(entry), 2),
             (reading(entry, plugin), 1), (age(entry, now), 1)]
    reasons = [{"points": points, "most": most, "why": why} for (points, why), most in parts]
    return {"points": sum(reason["points"] for reason in reasons), "reasons": reasons}
