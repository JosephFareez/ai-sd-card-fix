# AI SD Card & Flash Memory Card Fix (Windows PowerShell)

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)

Safely diagnose and repair corrupted **SD cards, microSD cards, and USB flash memory cards** on Windows (`Warning` / `Full Repair Needed` / volume bitmap corruption) **without formatting or losing data** — either by prompting an AI agent (**Antigravity**) or by running the included standalone PowerShell/Batch script directly **without AI**.

---

## Original Prompt

This workflow started from a single prompt:

> `fix sd card`

## Ready-to-Use AI Prompt (Copy & Paste for Any SD Card or USB Flash Drive)

Copy and paste this prompt into **Antigravity** (or any AI assistant with terminal access) to safely diagnose and repair any SD card, microSD card, or USB flash memory drive on Windows without accidental data loss:

```text
Inspect my connected removable SD cards and USB flash memory drives on Windows safely (read-only first) using Get-Disk, Get-Volume, and Get-Partition.
1. Identify the removable drive letter, filesystem (exFAT/FAT32/NTFS), health status, and whether files are currently readable.
2. Run a read-only `chkdsk <DriveLetter>:` scan (without /f) to check for filesystem corruption vs. physical bad sectors.
3. Do NOT format, clean, or modify the drive automatically. Report the exact diagnosis and ask me whether I want to:
   (a) back up readable files to another drive first, then repair in place with `chkdsk <DriveLetter>: /f /x`,
   (b) repair directly in place without backing up, or
   (c) stop without making changes.
4. After repairing, re-verify volume health (`Healthy / OK`), check if `FOUND.000` was created, and remind me to safely eject the card.
```

---

## How AI Diagnoses & Repairs Safely
1. **Read-only disk & volume inspection** (`Get-Disk`, `Get-Volume`, `Get-Partition`) identifies removable SD / microSD / USB flash drives and checks whether the filesystem is flagged as `Warning` / `Full Repair Needed` while files remain readable.
2. **Read-only filesystem scan** (`chkdsk E:`) pinpoints the exact cause before touching any data (for example, volume bitmap corruption with `0 KB in bad sectors`, confirming the flash memory hardware is healthy and formatting is unnecessary).
3. **In-place repair** (`chkdsk E: /f /x`) safely dismounts the volume and repairs filesystem errors in place without deleting user files.
4. **Post-repair verification** confirms `HealthStatus: Healthy` / `OperationalStatus: OK`, zero errors on re-scan, and reports any recovered orphaned fragments in `FOUND.000`.

---

## Repository Structure

```text
├── README.md
├── LICENSE
└── scripts/
    ├── fix-sd-card.ps1         # Standalone PowerShell script (interactive or CLI, no AI needed)
    └── fix-sd-card.bat         # Double-click Windows launcher for fix-sd-card.ps1
```

---

## Fix Without AI (Standalone Script)

You do **not** need an AI agent to use this fix. Just download the repo and run either:

### Option A — Interactive Double-Click (Easiest)
Double-click **`scripts\fix-sd-card.bat`** (or run `.\scripts\fix-sd-card.ps1` with no arguments). It will:
1. Automatically list your connected removable SD cards and USB flash drives.
2. Ask which drive letter to scan (read-only first).
3. Let you choose to **back up files first**, **repair in place** (`chkdsk /f /x`), or **exit without changes**.

### Option B — PowerShell CLI

```powershell
# 1. Read-only diagnosis (safe — makes no changes)
powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E

# 2. In-place repair without formatting
powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair

# 3. Back up files first, then repair in place
powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -BackupPath "D:\SD_Backup" -Repair
```

*(Works for SD cards, microSD cards, and USB flash memory drives formatted with exFAT, FAT32, or NTFS.)*

---

## Notes & Safety
* Running without `-Repair` only inspects disks, volumes, top-level folders, and performs a read-only `chkdsk` scan.
* Back up critical files before repairing any corrupted flash memory card whenever possible.
* Always use **Safely Remove Hardware / Eject** before removing an SD card or flash drive to prevent volume bitmap corruption.

---

<div dir="rtl">

## العربية — إصلاح بطاقات الذاكرة والفلاشات (SD / Flash Memory) بالذكاء الاصطناعي أو بالسكربت مباشرة دون تهيئة

تشخيص وإصلاح **بطاقات الذاكرة (SD / microSD) ووحدات الفلاش (USB Flash)** على نظام ويندوز عند ظهور تحذير `Warning / Full Repair Needed` بسبب خلل في خريطة القرص (Volume Bitmap) **دون تهيئة ودون حذف أي ملفات** — سواء باستخدام الذكاء الاصطناعي (**Antigravity**) أو بتشغيل السكربت المرفق مباشرة **دون الحاجة إلى ذكاء اصطناعي**.

### البرومبت الأصلي (Original Prompt)

> إصلاح بطاقة الذاكرة (SD Card).

*(النص الإنجليزي الأصلي المستخدم في الإنشاء: `fix sd card`)*

### برومبت جاهز للنسخ لإصلاح أي بطاقة ذاكرة أو فلاشة بالذكاء الاصطناعي

```text
افحص بطاقات الذاكرة (SD / microSD) ووحدات الفلاش (USB) المتصلة بنظام ويندوز بطريقة آمنة (قراءة فقط أولاً) باستخدام Get-Disk و Get-Volume و Get-Partition.
1. حدّد حرف القرص القابل للإزالة، ونظام الملفات (exFAT/FAT32/NTFS)، وحالة الصحة، وهل الملفات قابلة للقراءة حالياً.
2. شغّل فحصاً للقراءة فقط بأمر `chkdsk <DriveLetter>:` (دون خيار /f) للتحقق من وجود خلل في نظام الملفات مقابل القطاعات التالفة مادياً.
3. لا تقم بتهيئة القرص أو مسحه أو تعديله تلقائياً؛ اعرض التشخيص الدقيق واسألني هل أريد:
   (أ) نسخ الملفات القابلة للقراءة احتياطياً أولاً ثم الإصلاح بأمر `chkdsk <DriveLetter>: /f /x`،
   (ب) الإصلاح المباشر في مكانه دون نسخ احتياطي،
   (ج) التوقف دون إجراء أي تعديل.
4. بعد الإصلاح، أعد التحقق من سلامة القرص (`Healthy / OK`)، وتحقق من وجود مجلد `FOUND.000`، وذكّرني بالإخراج الآمن للبطاقة.
```

### الإصلاح دون ذكاء اصطناعي (السكربت المباشر)

1. **التشغيل التفاعلي السهل (نقر مزدوج):**
   افتح الملف `scripts\fix-sd-card.bat` — سيعرض لك بطاقات الذاكرة ووحدات الفلاش المتصلة، ويجري فحصاً آمناً أولاً، ثم يتيح لك اختيار النسخ الاحتياطي أو الإصلاح الفوري دون تهيئة.
2. **أو عبر PowerShell مباشرة:**
   ```powershell
   # فحص آمن دون أي تعديل:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E

   # إصلاح البطاقة أو الفلاشة في مكانها دون تهيئة:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair

   # نسخ احتياطي أولاً ثم الإصلاح:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -BackupPath "D:\SD_Backup" -Repair
   ```

</div>

---

## License

Licensed under the [MIT License](LICENSE).
