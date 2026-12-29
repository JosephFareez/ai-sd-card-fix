# AI SD Card & Flash Memory Card Fix (Windows PowerShell)

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)

Using AI (**Antigravity**) and Windows PowerShell to safely diagnose and repair corrupted **SD cards, microSD cards, and USB flash memory cards** (`Warning` / `Full Repair Needed` / volume bitmap corruption) **without formatting or losing data**.

---

## Original Prompt

This repository was created directly from the following prompt:

> `fix sd card`

### How AI Diagnosed & Repaired the Card Safely
1. **Read-only disk & volume inspection** (`Get-Disk`, `Get-Volume`, `Get-Partition`) identified a 128 GB (`119.08 GB`) exFAT SD card on `E:` (`Realtek PCIE Card Reader`, label `android`) flagged as `Warning` / `Full Repair Needed` with ~3.71 GB across 1,075 readable files.
2. **Read-only filesystem scan** (`chkdsk E:`) pinpointed the exact cause before touching any data:
   - `Corruption was found while examining the volume bitmap.`
   - `0 KB in bad sectors.` (the flash memory hardware is healthy — formatting is not required)
3. **In-place repair** (`chkdsk E: /f /x`) safely dismounted the volume and repaired the exFAT filesystem in place without deleting any files.
4. **Post-repair verification** confirmed `HealthStatus: Healthy`, `OperationalStatus: OK`, zero errors on re-scan, and 3 recovered orphaned fragments (~384 KB) saved in `E:\FOUND.000`.

---

## Repository Structure

```text
├── README.md
├── LICENSE
└── scripts/
    └── fix-sd-card.ps1         # Safe read-only diagnosis & optional in-place repair for SD / flash memory cards
```

---

## Quick Start

### 1. Read-Only Diagnosis (Safe — Makes No Changes)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E
```

### 2. In-Place Repair (Without Formatting)

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair
```

*(Works for SD cards, microSD cards, and USB flash memory drives formatted with exFAT, FAT32, or NTFS.)*

---

## Notes & Safety
* Running without `-Repair` only inspects disks, volumes, top-level folders, and performs a read-only `chkdsk` scan.
* Back up critical files before repairing any corrupted flash memory card whenever possible.
* Always use **Safely Remove Hardware / Eject** before removing an SD card or flash drive to prevent volume bitmap corruption.

---

<div dir="rtl">

## العربية (مصر) — استخدام الذكاء الاصطناعي لإصلاح كروت الميموري والفلاشات (SD / Flash Memory) بدون فورمات

استخدام الذكاء الاصطناعي (**Antigravity**) مع سكربت PowerShell خفيف وآمن لفحص وإصلاح **كروت الميموري (SD / microSD) والفلاشات (USB Flash)** على ويندوز لما يظهر تحذير `Warning / Full Repair Needed` بسبب تلف خريطة القرص (Volume Bitmap) **بدون فورمات وبدون حذف أي ملفات**.

### البرومبت الأصلي (Original Prompt)

> إصلاح كارت الميموري (SD Card).

*(النص الإنجليزي الأصلي المستخدم في الإنشاء: `fix sd card`)*

### كيف قام الذكاء الاصطناعي بالتشخيص والإصلاح بأمان
1. **الفحص الآمن** بأوامر `Get-Disk` و `Get-Volume` كشف إن القرص `E:` بنظام `exFAT` حالته `Warning / Full Repair Needed` وفيه 1,075 ملف قابل للقراءة (~3.71 جيجابايت).
2. **فحص القراءة فقط** بأمر `chkdsk E:` أوضح إن السبب تلف بسيط في خريطة القرص (`volume bitmap`) مع **0 KB قطاعات تالفة** — يعني الكارت سليم مادياً ومش محتاج فورمات.
3. **الإصلاح الفوري** بأمر `chkdsk E: /f /x` فصل القرص مؤقتاً وصلّح نظام الملفات في ثواني بدون مسح أي ملفات.
4. **التحقق بعد الإصلاح** أكد إن الحالة رجعت `Healthy / OK` بدون أي أخطاء، وتم استعادة 3 أجزاء مفقودة في `E:\FOUND.000`.

### خطوات التشغيل السريع

1. **فحص آمن بدون أي تعديل:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E
   ```
2. **إصلاح الكارت أو الفلاشة في مكانها بدون فورمات:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair
   ```

</div>

---

## License

Licensed under the [MIT License](LICENSE).
