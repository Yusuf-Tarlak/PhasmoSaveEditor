# -*- coding: utf-8 -*-
"""
Phasmophobia Save Editor / Kayıt Düzenleyici
--------------------------------------------
Decrypts SaveFile.txt, lets you edit level / prestige / money / experience,
takes a safe backup, then re-encrypts and writes it back.

Encryption: AES-128-CBC, PKCS7. The key is derived from a fixed secret via
PBKDF2-SHA1 (100 iterations); SALT = the first 16 bytes of the file (IV).
File format: [16-byte IV][encrypted JSON].
"""

import os
import re
import sys
import shutil
import hashlib
import locale
import subprocess
import datetime
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

APP_VERSION = "1.0.0"

# ---- AES dependency (pycryptodome). Auto-install if missing. ----
def _ensure_crypto():
    try:
        from Crypto.Cipher import AES  # noqa
        return
    except ImportError:
        pass
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pycryptodome"])
    except Exception as e:
        raise SystemExit("pycryptodome install failed. Run: pip install pycryptodome\n" + str(e))

_ensure_crypto()
from Crypto.Cipher import AES  # noqa: E402

SECRET = b"t36gref9u84y7f43g"
DEFAULT_PATH = os.path.join(
    os.path.expanduser("~"),
    "AppData", "LocalLow", "Kinetic Games", "Phasmophobia", "SaveFile.txt",
)

# Editable fields:  JSON key
FIELD_KEYS = ["NewLevel", "Prestige", "PlayersMoney", "Experience"]

# ----------------- Translations -----------------
STRINGS = {
    "tr": {
        "title": "Phasmophobia Kayıt Düzenleyici",
        "save_file": "Kayıt dosyası:",
        "browse": "Seç...",
        "load": "1) Yükle / Çöz",
        "values": "Değerler",
        "NewLevel": "Seviye",
        "Prestige": "Prestij",
        "PlayersMoney": "Para",
        "Experience": "Tecrübe",
        "save": "2) Kaydet (yedek alarak yaz)",
        "ready": "Hazır. Önce 'Yükle / Çöz' butonuna bas.",
        "lang": "Dil:",
        "loaded": "Çözüldü. Değerler yüklendi. Düzenleyip 'Kaydet'e bas.",
        "err": "Hata",
        "not_found": "Dosya bulunamadı:\n",
        "decrypt_err": "Çözme hatası",
        "load_first_t": "Önce yükle",
        "load_first_m": "Önce 'Yükle / Çöz' yapmalısın.",
        "game_open_t": "Oyun açık",
        "game_open_m": "Phasmophobia açık! Oyun kapanınca kendi kaydını yazar ve\ndeğişiklik silinir. Önce oyunu kapat.",
        "int_only": "Değerler tam sayı olmalı.",
        "backup_fail_t": "Yedek alınamadı",
        "backup_fail_m": "Yedek alınamadı (%s).\nYine de yaz?",
        "write_err": "Yazma hatası",
        "success_log": "BAŞARILI! Yeni değerler yazıldı ve doğrulandı. Yedek: _yedekler klasörü.",
        "success_t": "Tamam",
        "success_m": "Kayıt güncellendi ve doğrulandı!\nOyunu açıp kontrol et.",
        "verify_warn": "UYARI: Yazıldı ama doğrulama tam eşleşmedi.",
        "pick_title": "SaveFile.txt seç",
        "filetypes": [("Kayıt dosyası", "*.txt"), ("Tüm dosyalar", "*.*")],
    },
    "en": {
        "title": "Phasmophobia Save Editor",
        "save_file": "Save file:",
        "browse": "Browse...",
        "load": "1) Load / Decrypt",
        "values": "Values",
        "NewLevel": "Level",
        "Prestige": "Prestige",
        "PlayersMoney": "Money",
        "Experience": "Experience",
        "save": "2) Save (writes a backup first)",
        "ready": "Ready. Click 'Load / Decrypt' first.",
        "lang": "Language:",
        "loaded": "Decrypted. Values loaded. Edit them and click 'Save'.",
        "err": "Error",
        "not_found": "File not found:\n",
        "decrypt_err": "Decrypt error",
        "load_first_t": "Load first",
        "load_first_m": "You must 'Load / Decrypt' first.",
        "game_open_t": "Game running",
        "game_open_m": "Phasmophobia is running! It overwrites its save on exit,\nso changes would be lost. Close the game first.",
        "int_only": "Values must be integers.",
        "backup_fail_t": "Backup failed",
        "backup_fail_m": "Backup failed (%s).\nWrite anyway?",
        "write_err": "Write error",
        "success_log": "SUCCESS! New values written and verified. Backup in _yedekler folder.",
        "success_t": "Done",
        "success_m": "Save updated and verified!\nOpen the game and check.",
        "verify_warn": "WARNING: Written but verification did not fully match.",
        "pick_title": "Select SaveFile.txt",
        "filetypes": [("Save file", "*.txt"), ("All files", "*.*")],
    },
}


def detect_lang():
    try:
        code = (locale.getdefaultlocale()[0] or "").lower()
        return "tr" if code.startswith("tr") else "en"
    except Exception:
        return "en"


# ----------------- Crypto core -----------------
def _pad(b):
    p = 16 - (len(b) % 16)
    return b + bytes([p]) * p


def _unpad(b):
    return b[: -b[-1]]


def decrypt(data: bytes) -> str:
    iv = data[:16]
    key = hashlib.pbkdf2_hmac("sha1", SECRET, iv, 100, dklen=16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return _unpad(cipher.decrypt(data[16:])).decode("utf-8")


def encrypt(text: str) -> bytes:
    iv = os.urandom(16)
    key = hashlib.pbkdf2_hmac("sha1", SECRET, iv, 100, dklen=16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    return iv + cipher.encrypt(_pad(text.encode("utf-8")))


def read_int_field(text: str, key: str):
    m = re.search(
        r'"' + re.escape(key) + r'"\s*:\s*\{\s*"__type"\s*:\s*"int"\s*,\s*"value"\s*:\s*(-?\d+)',
        text,
    )
    return int(m.group(1)) if m else None


def write_int_field(text: str, key: str, value: int) -> str:
    return re.sub(
        r'("' + re.escape(key) + r'"\s*:\s*\{\s*"__type"\s*:\s*"int"\s*,\s*"value"\s*:\s*)-?\d+',
        lambda mo: mo.group(1) + str(value),
        text,
        count=1,
    )


def is_game_running() -> bool:
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq Phasmophobia.exe"],
            stderr=subprocess.DEVNULL, text=True,
        )
        return "Phasmophobia.exe" in out
    except Exception:
        return False


# ----------------- GUI -----------------
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = detect_lang()
        self.text_cache = None
        self.entries = {}
        self.labels = {}
        self._build()
        self.retranslate()

    def t(self, key):
        return STRINGS[self.lang][key]

    def _build(self):
        pad = {"padx": 10, "pady": 4}

        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=10, pady=(8, 0))
        self.labels["lang"] = ttk.Label(bar)
        self.labels["lang"].pack(side="left")
        self.lang_var = tk.StringVar(value=self.lang.upper())
        lang_menu = ttk.OptionMenu(
            bar, self.lang_var, self.lang.upper(), "TR", "EN", command=self._switch_lang
        )
        lang_menu.pack(side="left", padx=6)

        top = ttk.Frame(self)
        top.pack(fill="x", **pad)
        self.labels["save_file"] = ttk.Label(top)
        self.labels["save_file"].pack(anchor="w")
        row = ttk.Frame(top)
        row.pack(fill="x")
        self.path_var = tk.StringVar(value=DEFAULT_PATH)
        ttk.Entry(row, textvariable=self.path_var).pack(side="left", fill="x", expand=True)
        self.btn_browse = ttk.Button(row, command=self._browse)
        self.btn_browse.pack(side="left", padx=4)

        self.btn_load = ttk.Button(self, command=self.load)
        self.btn_load.pack(fill="x", padx=10, pady=6)

        self.box = ttk.LabelFrame(self)
        self.box.pack(fill="x", padx=10, pady=6)
        for i, key in enumerate(FIELD_KEYS):
            lbl = ttk.Label(self.box)
            lbl.grid(row=i, column=0, sticky="w", padx=8, pady=5)
            self.labels[key] = lbl
            e = ttk.Entry(self.box, width=20)
            e.grid(row=i, column=1, sticky="w", padx=8, pady=5)
            self.entries[key] = e

        self.btn_save = ttk.Button(self, command=self.save)
        self.btn_save.pack(fill="x", padx=10, pady=6)

        self.log = tk.Text(self, height=8, state="disabled", bg="#111", fg="#ddd", wrap="word")
        self.log.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        self.geometry("560x470")
        self.resizable(False, False)

    def retranslate(self):
        self.title("%s  v%s" % (self.t("title"), APP_VERSION))
        self.labels["lang"].config(text=self.t("lang"))
        self.labels["save_file"].config(text=self.t("save_file"))
        self.btn_browse.config(text=self.t("browse"))
        self.btn_load.config(text=self.t("load"))
        self.box.config(text=self.t("values"))
        for key in FIELD_KEYS:
            self.labels[key].config(text=self.t(key))
        self.btn_save.config(text=self.t("save"))

    def _switch_lang(self, choice):
        self.lang = choice.lower()
        self.retranslate()
        self._msg(self.t("ready"), reset=True)

    def _msg(self, s, reset=False):
        self.log.configure(state="normal")
        if reset:
            self.log.delete("1.0", "end")
        self.log.insert("end", s + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _browse(self):
        p = filedialog.askopenfilename(
            title=self.t("pick_title"),
            initialdir=os.path.dirname(self.path_var.get()),
            filetypes=self.t("filetypes"),
        )
        if p:
            self.path_var.set(p)

    def load(self):
        path = self.path_var.get()
        if not os.path.isfile(path):
            messagebox.showerror(self.t("err"), self.t("not_found") + path)
            return
        try:
            with open(path, "rb") as f:
                text = decrypt(f.read())
        except Exception as e:
            messagebox.showerror(self.t("decrypt_err"), str(e))
            return
        self.text_cache = text
        for key in FIELD_KEYS:
            val = read_int_field(text, key)
            self.entries[key].delete(0, "end")
            self.entries[key].insert(0, "" if val is None else str(val))
        self._msg(self.t("loaded"))

    def save(self):
        if self.text_cache is None:
            messagebox.showwarning(self.t("load_first_t"), self.t("load_first_m"))
            return
        if is_game_running():
            messagebox.showwarning(self.t("game_open_t"), self.t("game_open_m"))
            return

        path = self.path_var.get()
        text = self.text_cache
        try:
            for key in FIELD_KEYS:
                raw = self.entries[key].get().strip()
                if raw != "":
                    text = write_int_field(text, key, int(raw))
        except ValueError:
            messagebox.showerror(self.t("err"), self.t("int_only"))
            return

        try:
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            bdir = os.path.join(os.path.dirname(path), "_yedekler")
            os.makedirs(bdir, exist_ok=True)
            shutil.copy2(path, os.path.join(bdir, "SaveFile_%s.bak" % stamp))
        except Exception as e:
            if not messagebox.askyesno(self.t("backup_fail_t"), self.t("backup_fail_m") % e):
                return

        try:
            blob = encrypt(text)
            with open(path, "wb") as f:
                f.write(blob)
            check = decrypt(blob)
            ok = all(
                read_int_field(check, key) == int(self.entries[key].get().strip())
                for key in FIELD_KEYS if self.entries[key].get().strip() != ""
            )
        except Exception as e:
            messagebox.showerror(self.t("write_err"), str(e))
            return

        self.text_cache = text
        if ok:
            self._msg(self.t("success_log"))
            messagebox.showinfo(self.t("success_t"), self.t("success_m"))
        else:
            self._msg(self.t("verify_warn"))


if __name__ == "__main__":
    App().mainloop()
