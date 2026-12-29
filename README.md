# SD Card Fix (Windows PowerShell) + Multilingual Shorts Generator

Repair a corrupted exFAT SD card on Windows (`Warning` / `Full Repair Needed` / volume bitmap corruption) **without formatting or losing data**, plus the automated Python + FFmpeg pipeline used to produce vertical 9:16 **Arabic** and **Russian** YouTube Shorts / Facebook Reels explaining the workflow.

## What Was Done

1. **Read-only inspection** using `Get-Disk`, `Get-Volume`, and `Get-Partition` identified a 128 GB (`119.08 GB`) exFAT SD card on `E:` (`Realtek PCIE Card Reader`, label `android`) in state `Warning` / `Full Repair Needed` with ~3.71 GB across 1,075 readable files.
2. **Read-only filesystem scan** (`chkdsk E:`) pinpointed the exact cause:
   - `Corruption was found while examining the volume bitmap.`
   - `0 KB in bad sectors.` (card hardware healthy)
3. **In-place repair** (`chkdsk E: /f /x`) safely dismounted the volume and repaired the exFAT filesystem in place without formatting.
4. **Verification** confirmed `HealthStatus: Healthy`, `OperationalStatus: OK`, zero problems on re-scan, and 3 orphaned fragments (~384 KB) recovered to `E:\FOUND.000`.
5. **Multilingual Shorts generation** (`scripts/generate_shorts.py`) produced 1080×1920 @ 30fps vertical videos in **Arabic** (`ar-SA-HamedNeural`) and **Russian** (`ru-RU-DmitryNeural`) with custom visuals, Arabic RTL shaping, synchronized terminal animations, and ambient audio.

## Repository Contents

- `scripts/fix-sd-card.ps1` — Reusable PowerShell diagnostic and repair script.
- `scripts/generate_shorts.py` — Vertical 9:16 Shorts generator (Arabic & Russian) using `edge-tts`, Pillow, `arabic-reshaper`, `python-bidi`, NumPy, and FFmpeg.
- `prompts/user-prompts.md` — Exact prompts, narration scripts, and visual prompts used.
- `LICENSE` — MIT License.

## Usage

### 1. Diagnose and Repair an SD Card (Windows PowerShell)

```powershell
# Step 1: Read-only diagnosis (safe — makes no changes)
.\scripts\fix-sd-card.ps1 -DriveLetter E

# Step 2: Repair filesystem in place (without formatting)
.\scripts\fix-sd-card.ps1 -DriveLetter E -Repair
```

> Always back up critical files before repairing a corrupted drive, and use **Safely Remove Hardware / Eject** before removing the SD card.

### 2. Generate Arabic and Russian Shorts

```bash
pip install edge-tts pillow arabic-reshaper python-bidi numpy
python scripts/generate_shorts.py
```

Outputs are written to `output/sd_card_fix_ar.mp4` and `output/sd_card_fix_ru.mp4`.

## License

Licensed under the [MIT License](LICENSE).
