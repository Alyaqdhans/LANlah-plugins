<div align="center" dir="rtl">

<img src="https://raw.githubusercontent.com/Alyaqdhans/LANlah/main/assets/icon/lanlah-256.png" width="96" alt="أيقونة LANlah">

# إضافات LANlah

**يستطيع أي شخص أن ينشر إضافته هنا. يبنيها GitHub من شيفرتها، وتخبرك درجتها بمدى أمانها.**

[![الإضافات](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Falyaqdhans.github.io%2FLANlah-plugins%2Findex.json&query=%24.plugins.length&label=plugins&style=flat-square&labelColor=182120&color=9f4417)](https://alyaqdhans.github.io/LANlah/ar/plugins/)
[![القائمة](https://img.shields.io/github/actions/workflow/status/Alyaqdhans/LANlah-plugins/publish.yml?branch=main&style=flat-square&label=list&labelColor=182120&logo=githubactions&logoColor=white)](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml)
[![آخر تغيير](https://img.shields.io/github/last-commit/Alyaqdhans/LANlah-plugins?style=flat-square&label=last%20change&labelColor=182120&color=9f4417)](https://github.com/Alyaqdhans/LANlah-plugins/commits/main)
[![التوقيع](https://img.shields.io/badge/signed-Ed25519-9f4417?style=flat-square&labelColor=182120)](#تحقق-بنفسك)
[![الرخصة](https://img.shields.io/github/license/Alyaqdhans/LANlah-plugins?style=flat-square&labelColor=182120&color=9f4417&logo=gnu&logoColor=white)](LICENSE)

[**تصفّح الإضافات**](https://alyaqdhans.github.io/LANlah/ar/plugins/) ·
[**انشر إضافتك**](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml) ·
[اصنع إضافة](https://alyaqdhans.github.io/LANlah/make/your-first-plugin/) ·
[أبلغ عن مشكلة](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml) ·
[English](README.md)

</div>

<div dir="rtl">

[LANlah](https://github.com/Alyaqdhans/LANlah/blob/main/README.ar.md) برنامج للمكالمات الصوتية ومشاركة الشاشة والملفات والدردشة بين أجهزة الشبكة الواحدة، بلا خادم. وهذا المستودع هو قائمة إضافاته، وهي نفسها التي تجدها في LANlah تحت **الإعدادات ← الإضافات ← اكتشاف المزيد**.

## انشر إضافتك

1. ضع شيفرتها في مستودع عام على GitHub أو GitLab أو Codeberg، وأضف إليها رخصة.
2. نفّذ `lanlah plugin try .` في مجلدها، فهو يكشف معظم المشكلات على جهازك.
3. [املأ النموذج](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml). عنوان المستودع هو كل ما يحتاج إليه.

والباقي تلقائي، وتصلك النتيجة تعليقًا على نموذجك خلال دقائق:

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#182120","primaryTextColor":"#e6ebe7","primaryBorderColor":"#bf6531","lineColor":"#bf6531","textColor":"#bf6531"}}}%%
flowchart RL
    form(["عنوان مستودعك"]) --> build["تُبنى من آخر<br>إيداع فيه"]
    build --> try["تُختبر في بيئة<br>LANlah المعزولة"]
    try --> rate["درجة أمان<br>من 0 إلى 10"]
    rate --> read["يراجعها<br>شخص"]
    read --> sign(["تُوقَّع<br>وتدخل القائمة"])
```

لا ترفع ملفًا جاهزًا أبدًا. يبنيه GitHub من الشيفرة المتاحة للجميع، فلا يضطر أحد إلى الاكتفاء بكلامك عمّا بداخله.

**الصور** تُري الناس ما تفعله إضافتك. أضف حتى ست صور باستخدام `[[picture]]` في `plugin.toml` لتظهر في صفحتها على الموقع. وإن كانت الإضافة تأتي بألوان جديدة عرضتها الصفحة تلقائيًا.

**الإصدارات الجديدة** لا تحتاج إلى نموذج. ارفع رقم `version` في `plugin.toml` وادفع التغيير، وستجده القائمة خلال ست ساعات. ولا ينتظر المراجعة إلا إصدار يطلب صلاحيات أكثر من سابقه.

**ما لا يُقبل:** إضافات بلا رخصة، أو تفعل أشياء لا تذكرها، أو في شيفرتها أحرف غير مرئية، أو تنتحل اسم غيرها أو أيقونته، وكل ما صُنع لإيذاء الناس.

## كيف تُحسب درجة الأمان

أعلى درجة هي عشر نقاط، ويعرض LANlah والموقع سبب كل جزء منها.

| | النقاط | على أي أساس |
|---|---|---|
| **أسوأ ما قد تفعله** | 0 إلى 4 | أربع نقاط إن لم تحتج إلى أي صلاحية، وصفر إن كانت تقرأ الرسائل وتتصل بخادم. المهم هو ما يُسمح لها به، لا ما تعد به. |
| **مصدرها** | 0 إلى 2 | نقطة لأن GitHub يبنيها من شيفرتها. ونقطة ثانية إن كانت إصدارات مكتباتها محددة، وكل ما في الشيفرة قابلًا للقراءة، ولا ثغرات معروفة فيها. |
| **ما تفعله في الاختبار** | 0 إلى 2 | يضغط LANlah أزرارها ويرسل إليها صوتًا ورسائل ويسجّل ما تفعله. وتخسر نقطة إن طلبت صلاحيات لا تستخدمها. |
| **مراجعة الشيفرة** | 0 أو 1 | راجع شخص شيفرة هذا الإصدار بالذات، أو كانت الإضافة من صنع مشروع LANlah نفسه. |
| **مدتها في القائمة** | 0 أو 1 | أكثر من 30 يومًا دون مشكلة مؤكدة. |

الدرجة ليست ضمانًا. لكن الإضافة التي تحتاج إلى القليل لا تستطيع أن تضر كثيرًا، ومعظم النقاط تقيس ذلك. وفي كل الأحوال يسألك LANlah قبل أن تحصل الإضافة على أي صلاحية، ويمكنك سحبها متى شئت.

**الإعجابات أمر منفصل.** لكل إضافة صفحة نقاش يقول فيها الناس رأيهم. ويعرض LANlah عدد 👍 بجانب الإضافة، لكنه لا يغيّر درجة أمانها.

## أبلغ عن مشكلة

[املأ هذا النموذج](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml). وإن كانت الإضافة تضر الناس فيُرجى [الإبلاغ سرًّا](https://github.com/Alyaqdhans/LANlah-plugins/security/advisories/new) بدلًا منه.

تُسجَّل الإضافات الضارة في [`harmful.toml`](harmful.toml)، فيوقفها LANlah على كل الأجهزة ويذكر السبب. أما الأجهزة غير المتصلة بالإنترنت فيصلها الخبر من بقية الأجهزة في شبكتها.

## تحقق بنفسك

تستطيع أن تعيد على جهازك كل ما يجري هنا. تحتاج إلى [Python](https://www.python.org) 3.11 أو أحدث، وإلى LANlah 0.8.0 أو أحدث:

</div>

```sh
pip install -r tools/requirements.txt    # opens the pictures of plugins
python tools/check.py build dice out     # builds the plugin from source
python tools/check.py try dice out       # tests it and works out its score
python -m unittest discover -s tests     # tests these scripts
```

<div dir="rtl">

ويبحث الأمر الثالث أيضًا عن الثغرات المعروفة إن كان [osv-scanner](https://github.com/google/osv-scanner) مثبتًا لديك.

- يحسب [`tools/rate.py`](tools/rate.py) الدرجة كلها من المعلومات الموجودة في [`checked/`](checked).
- كل ملف موقّع بمفتاح هذه القائمة. لا يستخدم المفتاحَ إلا خطوة واحدة على GitHub، ويرفض LANlah أي ملف يدّعي أنه من هنا وليس عليه هذا التوقيع.
- ويؤكد GitHub أيضًا أين بُني الملف: `gh attestation verify dice.lanlah --repo Alyaqdhans/LANlah-plugins`

<details>
<summary><b>محتويات المستودع</b></summary>

| | |
|---|---|
| `plugins/` | ملف صغير لكل إضافة: مكان شيفرتها، والإصدارات التي رُوجعت |
| `checked/` | نتائج بنائها واختبارها، ويكتبها GitHub |
| `harmful.toml` | إضافات لا ينبغي لأحد استخدامها |
| `tools/` | برامج Python التي تقوم بكل هذا |
| [`index.json`](https://alyaqdhans.github.io/LANlah-plugins/index.json) | القائمة الجاهزة، يستخدمها LANlah والموقع، وتستطيع استخدامها أنت أيضًا |

</details>

<details>
<summary><b>للقائمين على القائمة</b></summary>

- **إضافة جديدة:** راجع الشيفرة عند الإيداع المذكور في `plugins/NAME.toml`، وأزل علامة `#` من سطري `[read]` ثم ادمج التغيير. يبني GitHub ذلك الإيداع بالذات، حتى لو تغيّرت الشيفرة بعده.
- **إصدار يطلب المزيد:** تُفتح له تذكرة عليها الوسم `wants-more`. راجع ما تغيّر وانسخ الأسطر من التذكرة إلى ملفه، فيُنشر في المرة التالية.
- **فحص إضافة من جديد:** [شغّل سير العمل](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml) واكتب اسمها.
- **بلاغ ثبتت صحته:** إن كان لا ينبغي لأحد استخدام الإضافة فأضفها إلى `harmful.toml`. وإن كانت معطلة فقط فاكتب `rests = { en = "why", ar = "لماذا" }` في ملفها. تبقى حينها في القائمة، ولا يستطيع أحد تثبيتها حتى يُزال هذا السطر.
- **إزالة إضافة:** احذف `plugins/NAME.toml`. ومن كانت لديه بقيت عنده.
- **المفتاح** محفوظ في السر `LIST_KEY` ضمن البيئة `list`، ولا يستخدمه إلا الفرع `main`. وتغييره يحتاج إلى إصدار جديد من LANlah، لأن المفتاح العام مدمج فيه.

</details>

## الرخصة

هذه القائمة وأدواتها برمجيات حرة برخصة [GPL، الإصدار 3 أو أحدث](LICENSE). ولكل إضافة رخصتها الخاصة، وتجدها في صفحتها.

</div>
