# Phasmophobia Kayıt Düzenleyici

<sub>[English](README.md) · **Türkçe**</sub>

[![Release](https://img.shields.io/github/v/release/Yusuf-Tarlak/PhasmoSaveEditor?label=indir&color=6FA8A4&style=flat-square)](https://github.com/Yusuf-Tarlak/PhasmoSaveEditor/releases/latest)
![Platform](https://img.shields.io/badge/platform-Windows-0078D4?style=flat-square)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Diller](https://img.shields.io/badge/aray%C3%BCz-English%20%2F%20T%C3%BCrk%C3%A7e-8A86B0?style=flat-square)
[![Lisans](https://img.shields.io/badge/lisans-MIT-7FA38A?style=flat-square)](LICENSE)

**Phasmophobia** kayıt dosyandaki (`SaveFile.txt`) seviye, prestij, para ve tecrübe değerlerini görüp düzenlemeni sağlayan küçük bir araç. Özellikle **kazara sıfırlanan ya da silinen kendi ilerlemeni geri yüklemek** için yapıldı. Arayüz Türkçe ve İngilizcedir.

| Yüklendi | Kaydedildi |
|---|---|
| ![Kayıt çözüldükten sonra seviye, prestij, para ve tecrübe değerlerini gösteren düzenleyici](docs/01-yuklendi-tr.png) | ![Yeni değerler yazıldıktan sonra günlükte başarı satırını gösteren düzenleyici](docs/02-kaydedildi-tr.png) |

<sub>Görüntüler uygulamanın kendisinden; gerçek bir oyun kaydı yerine deneme klasöründeki uydurma bir kayıtla alındı.</sub>

> [!WARNING]
> Yalnızca *kendi* kaybettiğin ilerlemeyi geri yüklemek içindir. Çok abartılı ya da yuvarlak değerler (ör. 999.999.999) oyun tarafından fark edilip sıfırlanabilir. Gerçekçi değerler kullan.

## Özellikler

- Kaydını çözer ve değerlerini gösterir; varsayılan kayıt konumu hazır gelir
- **Seviye / Prestij / Para / Tecrübe** değerlerini düzenler
- Her yazmadan önce tarih damgalı otomatik **yedek** alır (`_yedekler/`)
- Yeniden şifreler ve sonucu **doğrular**
- Oyun açıksa uyarır ve yazmayı reddeder
- **Türkçe + İngilizce** arayüz; sistem diline göre seçilir, üstten değiştirilebilir

## İndirme / Çalıştırma

### A seçeneği: EXE (Python gerekmez)

[Son sürümden](https://github.com/Yusuf-Tarlak/PhasmoSaveEditor/releases/latest) `PhasmoSaveEditor.exe` dosyasını indirip çalıştır.

Exe imzalı değildir; bu yüzden ilk çalıştırmada Windows SmartScreen uyarı gösterebilir.

### B seçeneği: Kaynaktan çalıştırma

[Python 3](https://python.org) gerekir.

```bash
pip install -r requirements.txt
python phasmo_editor.py
```

Windows'ta **`Baslat.bat`** dosyasına çift tıklaman da yeterli. Tek bağımlılığı (`pycryptodome`) eksikse uygulama ilk açılışta kendisi kurar.

## Kullanım

1. Phasmophobia'yı **kapat** (oyun kapanırken kendi kaydını üstüne yazar).
2. Uygulamayı aç.
3. **Yükle / Çöz** düğmesine bas: mevcut değerler gelir.
4. İstediğin değerleri değiştir.
5. **Kaydet** düğmesine bas: önce yedek alınır, sonra dosya yazılır ve doğrulanır.
6. Oyunu açıp kontrol et.

Yedekler kaydın yanında durur:
`...\Kinetic Games\Phasmophobia\_yedekler\SaveFile_<tarih>.bak`

Geri dönmek için bunlardan birinin adını `SaveFile.txt` yap.

## EXE'yi kendin üret

**`build_exe.bat`** dosyasına çift tıkla ya da:

```bash
pip install pyinstaller pycryptodome
pyinstaller --onefile --windowed --name PhasmoSaveEditor --hidden-import Crypto.Cipher.AES phasmo_editor.py
```

Sonuç `dist/PhasmoSaveEditor.exe` olur.

## Nasıl çalışır

Phasmophobia kaydını `SaveFile.txt` içinde tutar:

- **Şifreleme:** AES-128-CBC, PKCS7 dolgu.
- **Anahtar:** sabit bir gizli değerden **PBKDF2-SHA1, 100 yineleme** ile türetilir; **tuz, dosyanın ilk 16 baytıdır (IV)**.
- **Biçim:** `[16 baytlık IV][şifreli JSON]`.

Araç veriyi çözer, JSON içindeki sayısal alanları değiştirir, **yeni rastgele bir IV** üretir, yeniden şifreleyip geri yazar. Varsayılan kayıt yolu:
`%USERPROFILE%\AppData\LocalLow\Kinetic Games\Phasmophobia\SaveFile.txt`

## Sorumluluk reddi

Kinetic Games ile bir bağlantısı yoktur. Kişisel kayıt verisini kurtarmak için, [MIT lisansı](LICENSE) altında olduğu gibi sunulur. Nasıl kullandığından sen sorumlusun.
