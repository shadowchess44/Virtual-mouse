# ✋ Virtual Mouse

Kameranla bilgisayarını yönet. Elini havada tutup imleci hareket ettir, çimdikle tıklarsın. Ek donanım gerekmez, normal dizüstü kamerası yeter.

Hareketlerin hepsi senin makinende çalışır. Görüntü kaydedilmez, internete gitmez.

---

## İçindekiler

1. [Ne yapar](#ne-yapar)
2. [Kurulum](#kurulum)
3. [Tek el hareketleri](#tek-el-hareketleri)
4. [İki el: yeşil ve mavi](#iki-el-yeşil-ve-mavi)
5. [Çark sistemi](#çark-sistemi)
6. [Önizleme penceresinin tuşları](#önizleme-penceresinin-tuşları)
7. [Komut satırı](#komut-satırı)
8. [Linux notları](#linux-notları)
9. [Konuşmayı yazıya çevirme (STT)](#konuşmayı-yazıya-çevirme-stt)
10. [Dosya düzeni](#dosya-düzeni)
11. [Testler](#testler)
12. [Sorun giderme](#sorun-giderme)
13. [Gizlilik](#gizlilik)
14. [Lisans](#lisans)
15. [Yol haritası](#yol-haritası)

---

## Ne yapar

- Avucunu açıp hareket ettirirsin, imleç avucunun ortasını takip eder.
- Başparmak ve işaret parmağını birleştirip bırakırsın: tıklama. İki kez hızlı yaparsan çift tıklama.
- Çimdik yapıp basılı tutarsan sol tuş basılı kalır: pencereyi başlık çubuğundan çekebilir, dosya sürükleyebilir, kaydırıcı tutabilirsin. Parmaklarını açınca bırakır.
- Pencere boyutlandırma, geri/ileri, ses ve medya, büyütme, simge durumuna küçültme: hepsi iki elinle veya tek el işaretleriyle yapılır.
- İkinci elinle açılan **çark** ile tuş vuruşu, metin düzenleme ve masaüstü komutları yapılır.

İmleç, tıklama ve sürükleme anında çalışır. Diğer hareketler bir süre sabit kalınca tetiklenir; yanlışlıkla çalışmasın diye kısa bir onay süresi vardır.

---

## Kurulum

### Windows

1. Python 3.9 veya üstü kurulu olsun.
2. Depoyu indir: `git clone https://github.com/shadowchess44/Virtual-mouse.git`
3. `install.bat` dosyasına çift tıkla (paketleri kurar, modeli indirir).
4. `start.bat` ile başlat, ya da:

```bat
python virtual_mouse.py
```

### Linux

1. Python 3.9+, `xdotool` ve X11 oturumu gerekir.
2. Depoyu indir ve kur:

```bash
git clone https://github.com/shadowchess44/Virtual-mouse.git
cd Virtual-mouse
bash install-linux.sh
python3 virtual_mouse.py
```

Dağıtımına göre `xdotool` paketini kur:

```bash
sudo apt install xdotool        # Debian / Ubuntu
sudo dnf install xdotool        # Fedora
sudo pacman -S xdotool          # Arch
```

### Gereksinimler

`requirements.txt` içindekiler:

- `mediapipe` ve `opencv-contrib-python`: el algılama ve önizleme
- `numpy`
- `pywin32`: Windows'ta tuş basma ve pencere işleri
- `python-xlib`: Linux'ta pencere işleri
- `faster-whisper` ve `sounddevice`: konuşmayı yazıya çevirme (isteğe bağlı)

Model dosyası `hand_landmarker.task` uygulamanın yanında durur; ilk kurulumda indirilir.

---

## Tek el hareketleri

Avucun kameraya dönük olsun. Hareketler, parmağını oynatmadan hemen önce işaret ettiğin yerde çalışır.

| Hareket | Ne yapar |
| --- | --- |
| Açık el veya işaret parmağı havada | İmleci hareket ettirir (avucun ortasını takip eder) |
| Çimdik (başparmak + işaret), hızlı | Sol tıklama |
| Çimdik, iki kez hızlı | Çift tıklama |
| Çimdik ve basılı tut veya çimdikleyip sürükle | Sol tuş basılı kalır: pencere, dosya, metin, kaydırıcı sürükle. Parmakları açınca bırakır |
| Üç parmak yukarı (yüzük parmağı da) | Çift tıklama |
| İşaret + serçe (rock işareti) | Sağ tıklama |
| Başparmak yukarı | Yukarı kaydırma (basılı tutarsan hızlanır) |
| Zafer işareti (işaret + orta) | Aşağı kaydırma (basılı tutarsan hızlanır) |
| Zafer işareti ile hızlı sağa / sola sallama | İleri / geri (tarayıcı, dosya gezgini) |
| Başparmak + işaret + serçe açık | Medya: yukarı/aşağı ses, sağa/sola parça değiştir, sabit tutup bırak oynat/duraklat |
| Başparmak + serçe açık (telefon işareti) | İmlecin altındaki pencereyi büyüt |
| Yumruk, yaklaşık 0,4 saniye tut | İmlecin altındaki pencereyi simge durumuna küçült |
| Açık avuç, hızlı yukarı sallama | Pencereyi büyüt |
| İki elle çimdik | Pencere boyutlandır: aç = büyüt, kapat = küçült; iyice küçültüp bırak = simge durumuna indir, sonuna kadar açıp bırak = tam ekran |

Üç parmak, rock işareti ve telefon işareti bir kez çalışır. Aynı işi tekrar yapmak için başka bir hareket göster veya elini indir.

---

## İki el: yeşil ve mavi

Önizlemede senin elin **yeşil**, ikinci elin **mavi** çizilir.

- **Yeşil el** fareyi yönetir. İmleç, tıklama, sürükleme ve tek el hareketlerinin hepsi yeşil eldedir.
- **Mavi el** fareyi yönetmez. Onun işi çarkı açmak ve komut seçmektir. Ayrıca iki elle çimdik yapınca pencere boyutlandırma ikisinin arasındaki mesafeye göre çalışır.

İki el de aynı anda algılanır. Hangi elin fare olduğu, bir önceki karede imlecin bulunduğu yere en yakın el olarak seçilir; el değiştirsen bile kontrol kaybolmaz.

---

## Çark sistemi

Çark, mavi elinle açtığın 10 seçenekli bir çemberdir. Tuş takımına uzanmadan enter, kopyala, ekran görüntüsü gibi işleri yaparsın.

### Çarkı açma

Mavi elde **başparmağını bir parmağa değdir**. Hangi parmağa değdiğin çarkı seçer:

| Parmak çifti | Açılan çark |
| --- | --- |
| Başparmak + orta parmak | TUŞLAR |
| Başparmak + yüzük parmağı | METİN |
| Başparmak + serçe parmağı | MASAÜSTÜ |

Çimdik (başparmak + işaret) çark açmaz; o tıklama içindir.

### Çarkı çevirme ve seçme

- Çark açıkken **elini çevir**: avucunun baktığı yön seçili seçeneği belirler. Ekranda seçili seçenek sarı yanar.
- **Çimdik yap**: seçili iş çalışır ve çark kapanır.
- Parmağını kaldırırsan çark kısa bir süre sonra kendiliğinden kapanır; hiçbir iş yapılmaz.

### TUŞLAR çarkı (başparmak + orta parmak)

| # | Seçenek | Ne yapar |
| --- | --- | --- |
| 1 | enter | Enter tuşu (sesli aramayı onaylamak için) |
| 2 | sil | Geri silme |
| 3 | boşluk | Boşluk |
| 4 | esc | Esc |
| 5 | tab | Tab |
| 6 | shift | Shift |
| 7 | yukarı ok | Yukarı ok |
| 8 | aşağı ok | Aşağı ok |
| 9 | yenile | Sayfayı yeniler (F5) |
| 10 | adres çubuğu | Tarayıcının adres çubuğuna gider (Ctrl + L) |

### METİN çarkı (başparmak + yüzük parmağı)

| # | Seçenek | Kısayol |
| --- | --- | --- |
| 1 | kopyala | Ctrl + C |
| 2 | kes | Ctrl + X |
| 3 | yapıştır | Ctrl + V |
| 4 | geri al | Ctrl + Z |
| 5 | ileri al | Ctrl + Y |
| 6 | tümünü seç | Ctrl + A |
| 7 | sayfada ara | Ctrl + F |
| 8 | yeni sekme | Ctrl + T |
| 9 | sekmeyi kapat | Ctrl + W |
| 10 | sekmeler arası geç | Ctrl + Tab |

### MASAÜSTÜ çarkı (başparmak + serçe parmağı)

| # | Seçenek | Ne yapar |
| --- | --- | --- |
| 1 | ekran görüntüsü | Bölge seçerek ekran görüntüsü alır |
| 2 | uygulama değiştir | Alt + Tab |
| 3 | pencereyi kapat | Alt + F4 |
| 4 | masaüstünü göster | Windows'ta Win + D |
| 5 | ekranı kilitle | Oturumu kilitler |
| 6 | mikrofon aç/kapa | Konuşmayı yazıya çevirmeyi açar/kapatır (STT bağlanınca) |
| 7 | not defteri | Not defterini açar |
| 8 | hesap makinesi | Hesap makinesini açar |
| 9 | dosya gezgini | Dosya gezginini açar |
| 10 | uyku | Bilgisayarı uykuya alır |

Linux'ta karşılıklar: ekran görüntüsü için `gnome-screenshot`, `spectacle`, `xfce4-screenshooter` veya `scrot` sırayla denenir; not defteri için `gedit`, `kate`, `mousepad`, `xed`; hesap makinesi için `gnome-calculator`, `kcalc`, `galculator`; dosya gezgini için `nautilus`, `dolphin`, `thunar`. Hangisi kuruluysa o çalışır. Hiçbiri yoksa durum satırında "olmadı" yazar.

Önizlemede etiketler ASCII yazılır (örneğin "yukari ok"), çünkü OpenCV Türkçe harfleri çizemez. Uygulamanın kendi metinleri Türkçedir.

---

## Önizleme penceresinin tuşları

Önce önizleme penceresine bir kez tıkla, sonra tuşları kullan:

| Tuş | Ne yapar |
| --- | --- |
| `P` | Duraklat / devam et (fare tamamen sana geçer) |
| `C` | Sonraki kamera (örneğin telefonun kamerası) |
| `H` | Çimdik ayarını eline göre yap (20 saniye) |
| `R` | Ayar sırasında baştan başla |
| `S` | Ayar sırasında atla |
| `Q` veya `Esc` | Çık |

---

## Komut satırı

```bash
python virtual_mouse.py                 # normal çalıştır
python virtual_mouse.py --camera 1      # başka kamerayı kullan
python virtual_mouse.py --selftest      # kamera ve modeli dene, hiçbir şeyi kontrol etme
```

Geliştirici bayrakları (hareket örneklerini kaydetmek ve doğruluğu ölçmek için): `--record`, `--check`, `--record-taps`, `--record-all`, `--record-max`, `--record-peace`, `--record-media`.

---

## Linux notları

- **X11 gerekir.** Saf Wayland oturumunda uygulama kontrol edemez ve bunu açık bir hatayla söyler: "Wayland desteklenmiyor, X11 oturumu gerekli". Gizlice çalışmaz, yanlış tuş basmaz.
- Tuşlar `xdotool` ile basılır. `xdotool` kurulu değilse çark seçenekleri çalışmaz, durum satırında "olmadı" yazar.
- Pencere işleri `python-xlib` ile yapılır.
- Windows davranışı değişmez: Windows'ta `pywin32` kullanılır, aynı hareketler aynı işi yapar.

---

## Konuşmayı yazıya çevirme (STT)

Konuşmanı yazıya çevirip imlecin bulunduğu yere yazar.

- **Aç / kapa:** L işareti yap (başparmak ve işaret parmağı açık, orta, yüzük ve serçe kapalı). İşaret kaydı başlatır; aynı işareti tekrar yapınca kayıt durur, yazıya çevrilir ve yazılır.
- **Sürekli dinleme:** `--full` ile başlatırsan uygulama dinlemeyi bırakmaz; işaret yalnızca kaydı açıp kapatır.
- **Gereken:** `faster-whisper` ve `sounddevice`. Kurulu değilse konuşma özelliği sessizce kapalı kalır, uygulamanın geri kalanı normal çalışır.
- **İlk kullanım:** model ilk seferde indirilir, bu yüzden ilk çeviri biraz yavaş olur.
- **Durum:** önizlemede "STT: dinliyorum...", "STT: yaziyorum...", "STT: bitti" gibi yazılar görünür.

---

## Dosya düzeni

| Dosya | İşi |
| --- | --- |
| `virtual_mouse.py` | Ana uygulama: kamera, el algılama, hareketler, imleç, önizleme |
| `wheel.py` | Çark mantığı: 3 çark, 10'ar seçenek, hangi parmak hangi çarkı açar, seçim |
| `wheel_ui.py` | Çarkı önizlemeye çizer, seçimi uygular, Türkçe etiketleri ASCII'ye çevirir |
| `keys.py` | Tuş basma ve sistem işleri (Windows'ta pywin32, Linux'ta xdotool) |
| `control_windows.py`, `control_linux.py` | Platforma özel fare ve pencere kontrolü |
| `stt.py` | Konuşmayı yazıya çevirme (henüz ana programa bağlı değil) |
| `tests/` | Testler |
| `install.ps1`, `install.bat`, `install-linux.sh` | Kurulum betikleri |

---

## Testler

Kamera, pencere ve gerçek tuş basımı gerektirmeyen testler her yerde çalışır:

```bash
python -m unittest tests.test_wheel tests.test_keys tests.test_wheel_ui
```

Sadece Linux'ta çalışanlar:

```bash
python -m unittest tests.test_linux tests.test_stt
```

Testler sahte el noktalarıyla çarkı, tuş katmanını ve etiketleri dener; hiçbir tuşa gerçekten basmaz.

---

## Sorun giderme

- **Kamera görüntü vermiyor:** Zoom, Teams, Camera gibi kamerayı kullanan uygulamaları kapat. Kameranın fiziksel kapağı kapalı olabilir.
- **İmleç titriyor:** Işığı artır. Hareketin onay süresi kısa olduğu için çok hızlı hareketlerde imleç donar; normal hızda kullan.
- **Çimdik zor algılanıyor:** `H` tuşuyla çimdik ayarını eline göre yeniden yap.
- **Çark açılmıyor:** Başparmağını orta, yüzük veya serçe parmağının ucuna değdiğinden emin ol. Çimdik (başparmak + işaret) çark açmaz.
- **Çark seçenekleri çalışmıyor (Linux):** `xdotool` kurulu mu bak. Wayland oturumundaysan X11 oturumuna geç.
- **Farklı kamera:** `--camera 1` dene veya uygulama açıkken `C` tuşuna bas.

---

## Gizlilik

- Görüntü işleme tamamen senin bilgisayarında yapılır.
- Hiçbir görüntü kaydedilmez, hiçbir yere gönderilmez.
- Hesap, giriş, internet gerekmez. Yalnızca model dosyası ilk kurulumda indirilir.
- Uygulama yalnızca açıkken çalışır. Kapatınca kamera kapanır, arka planda hiçbir şey kalmaz.

---

## Lisans

MIT. Ayrıntı için `LICENSE` dosyasına bak.

---

## Yol haritası

- [x] Tek el hareketleri, iki elle pencere boyutlandırma
- [x] İkinci el (mavi), üç çark ve tuş katmanı
- [x] Çarkın önizlemede çizilmesi ve çimdikle seçim
- [x] Konuşmayı yazıya çevirme: L işaretiyle aç/kapa ve `--full` modu
- [x] Önizlemedeki durum metinlerinin Türkçeleştirilmesi
- [ ] Linux'ta gerçek masaüstünde denenmesi

Katkı ve hata bildirimi için `CONTRIBUTING.md` dosyasına bak.
