# Prompts Used

## 1. Original User Prompts

### Prompt 1 — Fix the SD Card
```text
fix sd card
```

### Prompt 2 — Create Shorts, Publish, and Open-Source on GitHub
```text
what you did, create shorts in arabic and russian and post it on youtube and facebook, add the prompt and code to my github and add MIT License
```

---

## 2. Visual Background Generation Prompts (Nano Banana)

### Warning Background (`assets/bg_warning.png`)
```text
A sleek, modern dark-mode tech illustration (9:16 vertical aspect ratio) featuring a subtle glowing microSD card floating near the bottom third on a deep charcoal-navy background (#0B1020) with subtle warm amber-red warning circuit traces and soft volumetric bokeh. Keep the upper and middle areas dark, clean, and uncluttered so bright overlay text and a terminal window remain highly legible. No text, no letters, no numbers, no watermarks.
```

### Healthy Background (`assets/bg_healthy.png`)
```text
A sleek, modern dark-mode tech illustration (9:16 vertical aspect ratio) featuring a subtle glowing microSD card floating near the bottom third on a deep charcoal-navy background (#0B1020) with vibrant emerald-green and cyan healthy circuit traces and soft volumetric light. Keep the upper and middle areas dark, clean, and uncluttered so bright overlay text and a terminal window remain highly legible. No text, no letters, no numbers, no watermarks.
```

---

## 3. Narration Scripts

### Arabic Short (`ar-SA-HamedNeural`, rate `+18%`)
1. **Hook:** كرت الذاكرة يطلب إصلاح؟ لا تفرمته! شاهد كيف أصلحت كرت 128 غيغابايت بدون فقدان أي ملف.
2. **Inspect:** أول خطوة: فحص آمن عبر باور شيل بأوامر Get-Disk و Get-Volume. القرص E بنظام exFAT أظهر تحذيراً، لكن أكثر من ألف ملف كانت سليمة.
3. **Scan:** شغلنا فحص القراءة فقط chkdsk E. النتيجة: تلف بسيط في خريطة القرص وصفر قطاعات تالفة، الكرت سليم مادياً.
4. **Repair:** الحل بأمر واحد: chkdsk E سلاش F سلاش X لفصل القرص مؤقتاً وإصلاح نظام الملفات فوراً بدون فورمات.
5. **Verify:** خلال ثوانٍ رجع الكرت سليماً وكل ملفاتك بأمان، مع استعادة 3 أجزاء في FOUND.000. استخدم الإخراج الآمن دائماً، والكود كامل على GitHub!

### Russian Short (`ru-RU-DmitryNeural`, rate `+14%`)
1. **Hook:** Карта памяти требует исправления? Не форматируйте её! Смотрите, как я починил SD-карту на 128 гигабайт без потери файлов.
2. **Inspect:** Сначала безопасная диагностика в PowerShell: Get-Disk и Get-Volume. Диск E с exFAT показал ошибку и требовал ремонта, но все файлы читались.
3. **Scan:** Запускаем проверку только для чтения: chkdsk E. Нашли сбой битовой карты тома и ноль битых секторов — карта аппаратно исправна.
4. **Repair:** Исправляем одной командой: chkdsk E слэш F слэш X. Она размонтирует том и чинит файловую систему на месте.
5. **Verify:** Через секунды диск здоров, все 1078 файлов на месте, а 3 фрагмента в FOUND.000. Используйте безопасное извлечение! Скрипт на GitHub под MIT.
