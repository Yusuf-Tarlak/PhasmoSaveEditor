# Phasmophobia Save Editor

A small GUI tool to view and edit your **Phasmophobia** save file (`SaveFile.txt`) — level, prestige, money and experience. Built for **recovering your own accidentally lost / reset progress**. Bilingual UI (English / Turkish).

> ⚠️ Use it only to restore *your own* progress. Extremely high or round values (e.g. 999,999,999) can be flagged and reset by the game. Keep values realistic.

---

## Features
- 🔓 Auto-detects, decrypts and shows your save values
- ✏️ Edit **Level / Prestige / Money / Experience**
- 💾 Automatic timestamped **backup** before every write (`_yedekler/`)
- ✅ Re-encrypts and **verifies** the result
- ⚠️ Warns (and refuses to write) if the game is running
- 🌍 **English + Turkish** UI (auto-detected, switchable)

---

## Download / Run

### Option A — EXE (no Python needed)
Download `PhasmoSaveEditor.exe` from the [Releases](../../releases) page and run it.

### Option B — Run from source
Requires [Python 3](https://python.org).

```bash
pip install -r requirements.txt
python phasmo_editor.py
```

On Windows you can also just double-click **`Baslat.bat`** — it installs the
dependency automatically on first run.

---

## How to use
1. **Close Phasmophobia** (it overwrites its save on exit).
2. Launch the app.
3. Click **Load / Decrypt** — current values appear.
4. Edit the values you want.
5. Click **Save** — a backup is taken, then the file is written and verified.
6. Open the game and check.

Backups are stored next to the save at:
`...\Kinetic Games\Phasmophobia\_yedekler\SaveFile_<timestamp>.bak`
To roll back, rename one of those to `SaveFile.txt`.

---

## Build the EXE yourself
Double-click **`build_exe.bat`**, or:

```bash
pip install pyinstaller pycryptodome
pyinstaller --onefile --windowed --name PhasmoSaveEditor --hidden-import Crypto.Cipher.AES phasmo_editor.py
```
The result is `dist/PhasmoSaveEditor.exe`.

---

## How it works
Phasmophobia stores its save in `SaveFile.txt`:

- **Cipher:** AES-128-CBC, PKCS7 padding.
- **Key:** derived from a fixed secret with **PBKDF2-SHA1, 100 iterations**, where the **salt is the file's first 16 bytes (the IV)**.
- **Format:** `[16-byte IV][encrypted JSON]`.

The tool decrypts the blob, edits the numeric fields in the JSON, generates a **new random IV**, re-encrypts and writes it back. Default save path:
`%USERPROFILE%\AppData\LocalLow\Kinetic Games\Phasmophobia\SaveFile.txt`

---

## Türkçe

**Phasmophobia Kayıt Düzenleyici** — kayıt dosyandaki seviye, prestij, para ve
tecrübe değerlerini görüp düzenlemeni sağlayan küçük bir araç. Özellikle
**kazara sıfırlanan/silinen kendi ilerlemeni geri yüklemek** için yapıldı.

**Kullanım:**
1. Phasmophobia'yı **kapat**.
2. `Baslat.bat`'a çift tıkla (ya da `.exe`'yi çalıştır).
3. **Yükle / Çöz** → mevcut değerler gelir.
4. Değerleri değiştir → **Kaydet** (önce otomatik yedek alır, sonra yazar ve doğrular).
5. Oyunu açıp kontrol et.

> ⚠️ Sadece kendi kaybettiğin ilerlemeyi geri yüklemek içindir. Çok abartılı
> değerler oyun tarafından fark edilip sıfırlanabilir; gerçekçi değerler kullan.

---

## Disclaimer
Not affiliated with Kinetic Games. Provided as-is under the MIT license, for
personal save-data recovery. You are responsible for how you use it.
