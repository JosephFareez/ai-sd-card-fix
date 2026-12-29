# AI SD Card & Flash Memory Card Fix (Windows PowerShell)

[![License: MIT](https://img.shields.io/badge/License-MIT-emerald.svg)](LICENSE)

Safely diagnose and repair corrupted **SD cards, microSD cards, and USB flash memory cards** on Windows (`Warning` / `Full Repair Needed` / volume bitmap corruption) **without formatting or losing data** — either by prompting an AI agent (**Antigravity**) or by running the included standalone PowerShell/Batch script directly **without AI**.

---

## Original Prompt (Using AI)

This workflow was created directly from the following prompt:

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

## العربية (مصر) — إصلاح كروت الميموري والفلاشات (SD / Flash Memory) بالذكاء الاصطناعي أو بالسكربت مباشرة بدون فورمات

فحص وإصلاح **كروت الميموري (SD / microSD) والفلاشات (USB Flash)** على ويندوز لما يظهر تحذير `Warning / Full Repair Needed` بسبب تلف خريطة القرص (Volume Bitmap) **بدون فورمات وبدون حذف أي ملفات** — سواء باستخدام الذكاء الاصطناعي (**Antigravity**) أو بتشغيل السكربت المرفق مباشرة **بدون الحاجة لذكاء اصطناعي**.

### البرومبت الأصلي (Original Prompt)

> إصلاح كارت الميموري (SD Card).

*(النص الإنجليزي الأصلي المستخدم في الإنشاء: `fix sd card`)*

### الإصلاح بدون ذكاء اصطناعي (السكربت المباشر)

1. **التشغيل السهل (ضغطة مزدوجة):**
   افتح الملف `scripts\fix-sd-card.bat` — هيعرض لك كروت الميموري والفلاشات المتصلة، ويعمل فحص آمن الأول، ويديك اختيار النسخ الاحتياطي أو الإصلاح الفوري بدون فورمات.
2. **أو عبر PowerShell مباشرة:**
   ```powershell
   # فحص آمن بدون أي تعديل:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E

   # إصلاح الكارت أو الفلاشة في مكانها بدون فورمات:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -Repair

   # نسخ احتياطي أولاً ثم الإصلاح:
   powershell -ExecutionPolicy Bypass -File .\scripts\fix-sd-card.ps1 -DriveLetter E -BackupPath "D:\SD_Backup" -Repair
   ```

</div>

---

## License

Licensed under the [MIT License](LICENSE).
