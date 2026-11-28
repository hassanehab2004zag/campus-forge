# Campus Forge

**[English version](README.md)**

أداة مجانية ومفتوحة المصدر لأتمتة شبكات الـcampus. بتوصف الشبكة مرة واحدة في ملف YAML
والأداة بتولّد وبتبعت إعدادات Cisco IOS لوحدها: **VLANs و trunk ports و VTP و HSRP و
LACP/port-channels و STP**.

اتعملت كأداة تعليمية مع كورسات الـnetwork automation (Netmiko + Python). وهي آمنة
افتراضيًا: كل أمر بيبقى تجربة (dry-run) لحد ما تكتب `--apply`، وبياخد نسخة احتياطية
قبل أي تغيير، والرجوع للقديم أمر واحد.

## المميزات

- **ملف YAML واحد** بيوصف الـVLANs والـVTP وأولويات الـSTP والـaccess ports والـtrunks
  والـport-channels والـHSRP لكل الأجهزة.
- **قوالب Jinja2** بتولّد إعدادات Cisco IOS نضيفة ومرتبة.
- **تجربة قبل التنفيذ**: بيعرضلك الفرق بين الكونفيج الحالي والمطلوب قبل ما يبعت أي حاجة.
- **نسخة احتياطية قبل كل تغيير**، وتأكيد بعد التغيير، وأمر `rollback` بيرجع الكونفيج القديم.
- **Mock backend** (على ملفات) عشان تجرب كل حاجة من غير أي أجهزة حقيقية، وفيه backend
  بـNetmiko للأجهزة الحقيقية في اللاب.
- **تقرير HTML باللغتين** (عربي/إنجليزي، RTL) تقدر تفتحه على الموبايل.

## التثبيت

```bash
git clone https://github.com/hassanehab2004zag/campus-forge && cd campus-forge
python -m venv .venv && .venv\Scripts\activate
pip install -e .
```

## تجربة سريعة (من غير أجهزة)

```bash
campus-forge demo
```

هيعمل preview وبعدين apply وبعدين تأكيد على سويتشات وهمية، وهيطلعلك تقرير في
`campus-data/report.html`.

## الاستخدام الحقيقي

1. اعمل نسخة من `examples/site.yaml` وعدّلها: أجهزتك والـVLANs والـtrunks والـHSRP.
2. للأجهزة الحقيقية خلّي `backend: netmiko` وحط البيانات في متغيرات بيئة
   (`CAMPUS_USERNAME` و `CAMPUS_PASSWORD`)، متكتبش باسورد في الـYAML أبدًا.
3. المعاينة: `campus-forge preview -i site.yaml`
4. التنفيذ: `campus-forge apply -i site.yaml --apply -o report.html --lang ar`
5. الرجوع: `campus-forge rollback -i site.yaml --device sw-core-01`

> جرّب في لاب الأول دايمًا، وخد موافقة قبل ما تشغّل أي أتمتة على شبكة شغالة.

## الرخصة

MIT - شوف ملف [LICENSE](LICENSE).
