# Phasmophobia Save Editor

<sub>**English** · [Türkçe](README.tr.md)</sub>

[![Release](https://img.shields.io/github/v/release/Yusuf-Tarlak/PhasmoSaveEditor?label=download&color=6FA8A4&style=flat-square)](https://github.com/Yusuf-Tarlak/PhasmoSaveEditor/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4?style=flat-square)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Languages](https://img.shields.io/badge/UI-English%20%2F%20T%C3%BCrk%C3%A7e-8A86B0?style=flat-square)
[![License](https://img.shields.io/badge/license-MIT-7FA38A?style=flat-square)](LICENSE)

A small GUI tool to view and edit your **Phasmophobia** save file (`SaveFile.txt`): level, prestige, money and experience. Built for **recovering your own accidentally lost or reset progress**. The interface is in English and Turkish.

| Loaded | Saved |
|---|---|
| ![The editor after decrypting a save, showing level, prestige, money and experience](docs/01-loaded-en.png) | ![The editor after writing new values, with the success line in the log](docs/02-saved-en.png) |

<sub>Screenshots of the app itself, taken with a made-up demo save in a demo folder rather than a real game save.</sub>

> [!WARNING]
> Use it only to restore *your own* progress. Extremely high or round values (e.g. 999,999,999) can be flagged and reset by the game. Keep values realistic.

## Features

- Decrypts your save and shows its values; the default save location is filled in for you
- Edit **Level / Prestige / Money / Experience**
- Automatic timestamped **backup** before every write (`_yedekler/`)
- Re-encrypts and **verifies** the result
- Warns, and refuses to write, if the game is running
- **English + Turkish** interface, picked from your system language and switchable at the top

## Download / Run

### Option A: EXE (no Python needed)

Download `PhasmoSaveEditor.exe` from the [latest release](https://github.com/Yusuf-Tarlak/PhasmoSaveEditor/releases/latest) and run it.

The exe is not code-signed, so Windows SmartScreen may show a warning the first time you run it.

### Option B: Run from source

Requires [Python 3](https://python.org).

```bash
pip install -r requirements.txt
python phasmo_editor.py
```

On Windows you can also just double-click **`Baslat.bat`**. The app installs its one dependency (`pycryptodome`) automatically on first run if it is missing.

## How to use

1. **Close Phasmophobia** (it overwrites its save on exit).
2. Launch the app.
3. Click **Load / Decrypt**: the current values appear.
4. Edit the values you want.
5. Click **Save**: a backup is taken, then the file is written and verified.
6. Open the game and check.

Backups are stored next to the save at:
`...\Kinetic Games\Phasmophobia\_yedekler\SaveFile_<timestamp>.bak`

To roll back, rename one of those to `SaveFile.txt`.

## Build the EXE yourself

Double-click **`build_exe.bat`**, or:

```bash
pip install pyinstaller pycryptodome
pyinstaller --onefile --windowed --name PhasmoSaveEditor --hidden-import Crypto.Cipher.AES phasmo_editor.py
```

The result is `dist/PhasmoSaveEditor.exe`.

## How it works

Phasmophobia stores its save in `SaveFile.txt`:

- **Cipher:** AES-128-CBC, PKCS7 padding.
- **Key:** derived from a fixed secret with **PBKDF2-SHA1, 100 iterations**, where the **salt is the file's first 16 bytes (the IV)**.
- **Format:** `[16-byte IV][encrypted JSON]`.

The tool decrypts the blob, edits the numeric fields in the JSON, generates a **new random IV**, re-encrypts and writes it back. Default save path:
`%USERPROFILE%\AppData\LocalLow\Kinetic Games\Phasmophobia\SaveFile.txt`

## Disclaimer

Not affiliated with Kinetic Games. Provided as-is under the [MIT license](LICENSE), for personal save-data recovery. You are responsible for how you use it.
