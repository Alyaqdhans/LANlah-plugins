<div align="center">

<img src="https://raw.githubusercontent.com/Alyaqdhans/LANlah/main/assets/icon/lanlah-256.png" width="96" alt="أيقونة LANlah">

# إضافات LANlah

**يصنعها أي شخص، وتُبنى أمام الجميع، وتُقيَّم بما تستطيع فعله.**

[![الإضافات](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Falyaqdhans.github.io%2FLANlah-plugins%2Findex.json&query=%24.plugins.length&label=plugins&style=flat-square&labelColor=182120&color=9f4417)](https://alyaqdhans.github.io/LANlah/ar/plugins/)
[![القائمة](https://img.shields.io/github/actions/workflow/status/Alyaqdhans/LANlah-plugins/publish.yml?branch=main&style=flat-square&label=list&labelColor=182120&logo=githubactions&logoColor=white)](https://github.com/Alyaqdhans/LANlah-plugins/actions/workflows/publish.yml)
[![الرخصة](https://img.shields.io/github/license/Alyaqdhans/LANlah-plugins?style=flat-square&labelColor=182120&color=9f4417&logo=gnu&logoColor=white)](LICENSE)

[**تصفّحها**](https://alyaqdhans.github.io/LANlah/ar/plugins/) ·
[**أضف إضافتك**](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml) ·
[كيف تصنع إضافة](https://alyaqdhans.github.io/LANlah/make/your-first-plugin/) ·
[الإبلاغ عن إضافة](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml) ·
[English](README.md)

</div>

<div dir="rtl">

[LANlah](https://github.com/Alyaqdhans/LANlah) محادثات وأصوات وشاشات وملفات بين أجهزة الشبكة الواحدة، دون خادم. وهذه قائمة الإضافات التي يعرضها في *الإعدادات، الإضافات، البحث عن إضافات*.

## أضف إضافتك

1. ضع شيفرتها في مستودع عام على GitHub أو GitLab أو Codeberg، ومعها رخصة.
2. نفّذ `lanlah plugin try .` في مجلدها، فيخبرك بما ستقوله هذه القائمة.
3. [املأ النموذج](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=add.yml). لا يحتاج إلا إلى العنوان.

والباقي يتم تلقائيًا، ويأتيك الجواب تحت نموذجك مباشرة: يبني GitHub الإضافة من الشيفرة نفسها، ثم تُجرَّب داخل صندوق LANlah المغلق، ثم تُقيَّم من 0 إلى 10، ثم يقرؤها شخص، ثم تُوقَّع وتدخل القائمة.

لا ترسل ملفًا جاهزًا أبدًا. يصنعه GitHub من الشيفرة التي يستطيع الجميع قراءتها، فلا حاجة إلى أن يصدّقك أحد.

**الصور** تسهّل الفهم. اذكر حتى ست صور باستخدام `[[picture]]` في `plugin.toml` فتظهر في صفحتها على الموقع. أما ألوان المظهر فتُعرض هناك تلقائيًا.

**الإصدارات الجديدة** لا تحتاج إلى شيء: ارفع `version` في `plugin.toml` وادفع التغيير. تبحث القائمة عنها كل ست ساعات. ولا ينتظر قراءةَ شخصٍ إلا إصدارٌ يطلب أكثر مما طلبه سابقه.

**ما لا يدخل القائمة:** ما ليس له رخصة، وما يفعل شيئًا لا يذكره، وما في شيفرته أحرف لا يراها أحد، وما ينتحل اسم غيره أو أيقونته، وكل ما صُنع لإيذاء الناس.

## ما مدى أمان الإضافة؟

لكل إضافة حتى عشر نقاط، ولكل نقطة سبب يعرضه LANlah والموقع.

| | النقاط | ما يُحسب |
|---|---|---|
| **أسوأ ما تستطيع فعله** | 0 إلى 4 | أربع إن لم تحتج إلى شيء، ولا شيء إن كانت ترى الرسائل وتتواصل مع خوادم. لا يهم هنا ما تَعِد به، بل ما يُسمح لها به. |
| **من أين أتت** | 0 إلى 2 | يبنيها GitHub كلها من شيفرتها. والنقطة الثانية لشيفرة تحدد بدقة ما يدخل فيها غيرها، ويمكن قراءة كل ما فيها، ولا تستخدم ما فيه ثغرات معروفة. |
| **ما تفعله عند تجربتها** | 0 إلى 2 | يضغط LANlah أزرارها ويرسل إليها أصواتًا ورسائل، ويدوّن ما تفعله. وتخسر نقطة إن طلبت أكثر مما تستخدم. |
| **هل قرأها أحد** | 0 أو 1 | قرأ شخص شيفرة هذا الإصدار نفسه، أو أتت من LANlah نفسه. |
| **منذ متى هي هنا** | 0 أو 1 | أكثر من 30 يومًا دون بلاغ صحيح عنها. |

التقييم ليس وعدًا. لكن الإضافة التي لا تحتاج إلا إلى القليل لا تستطيع أن تضر كثيرًا، وعلى هذا يقوم معظم النقاط. ومهما طلبت، يسألك LANlah أولًا، ولك أن تتراجع متى شئت.

**أما الإعجاب فأمر آخر.** لكل إضافة صفحة يقول فيها الناس رأيهم. يظهر عدد 👍 بجانبها، ولا يغيّر تقييم أمانها أبدًا.

## في إحداها مشكلة

[أبلغ عنها](https://github.com/Alyaqdhans/LANlah-plugins/issues/new?template=report.yml). وإن كانت تضر الناس فأبلغ عنها [سرًا](https://github.com/Alyaqdhans/LANlah-plugins/security/advisories/new) من فضلك.

كل ما يثبت ضرره يُكتب في [`harmful.toml`](harmful.toml)، فيوقفه LANlah أينما كان ويذكر السبب، ويخبر به القريبين الذين لا يتصلون بالإنترنت.

## هل أستطيع التحقق بنفسي؟

نعم، من كل شيء. تحتاج إلى Python 3.11 أو أحدث و LANlah 0.8.0 أو أحدث:

</div>

```sh
python tools/check.py build dice out     # يبنيها من شيفرتها
python tools/check.py try dice out       # يجرّبها ويقيّمها
gh attestation verify dice.lanlah --repo Alyaqdhans/LANlah-plugins
```

<div dir="rtl">

التقييم كله في [`tools/rate.py`](tools/rate.py)، وكل ما يدخل فيه موجود في [`checked/`](checked). والملفات موقّعة بمفتاح هذه القائمة، ولا تستخدمه إلا خطوة واحدة على GitHub. ويرفض LANlah كل ما يدّعي أنه من هنا وليس كذلك.

## الرخصة

هذه القائمة وأدواتها برمجيات حرة وفق [GPL، الإصدار 3 أو أحدث](LICENSE). ولكل إضافة رخصتها المذكورة بجانبها.

</div>
