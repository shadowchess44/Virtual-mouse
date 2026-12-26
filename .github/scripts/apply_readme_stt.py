"""README'nin STT bolumunu gunceller (tek seferlik)."""

import sys
from pathlib import Path

P = Path("README.md")

EDITS = [
    (
        "`stt.py` modülü hazırdır: `faster-whisper` ile yazıya çevirir, `sounddevice` ile mikrofonu dinler, "
        "yazıyı `type_fn` ile imlecin bulunduğu yere yazar. Ayarı kapatıp açmak için `toggle()` vardır; "
        "`full_mode` açıkken uygulama sürekli dinler.\n\n"
        "**Durum:** modül henüz ana programa bağlı değil. Bağlanana kadar çarktaki \"mikrofon aç/kapa\" "
        "seçeneği \"STT yok\" der. `faster-whisper` ve `sounddevice` kurulu değilse uygulamanın geri kalanı "
        "normal çalışır.",
        "Konuşmanı yazıya çevirip imlecin bulunduğu yere yazar.\n\n"
        "- **Aç / kapa:** L işareti yap (başparmak ve işaret parmağı açık, orta, yüzük ve serçe kapalı). "
        "İşaret kaydı başlatır; aynı işareti tekrar yapınca kayıt durur, yazıya çevrilir ve yazılır.\n"
        "- **Sürekli dinleme:** `--full` ile başlatırsan uygulama dinlemeyi bırakmaz; işaret yalnızca "
        "kaydı açıp kapatır.\n"
        "- **Gereken:** `faster-whisper` ve `sounddevice`. Kurulu değilse konuşma özelliği sessizce kapalı "
        "kalır, uygulamanın geri kalanı normal çalışır.\n"
        "- **İlk kullanım:** model ilk seferde indirilir, bu yüzden ilk çeviri biraz yavaş olur.\n"
        "- **Durum:** önizlemede \"STT: dinliyorum...\", \"STT: yaziyorum...\", \"STT: bitti\" gibi "
        "yazılar görünür.",
    ),
    (
        "- [ ] Konuşmayı yazıya çevirmenin ana programa bağlanması (el işaretiyle aç/kapa, `full_mode`)\n"
        "- [ ] Önizlemedeki durum metinlerinin tamamen Türkçeleştirilmesi",
        "- [x] Konuşmayı yazıya çevirme: L işaretiyle aç/kapa ve `--full` modu\n"
        "- [x] Önizlemedeki durum metinlerinin Türkçeleştirilmesi",
    ),
]


def main():
    text = P.read_text(encoding="utf-8")
    if "L işareti yap" in text:
        print("README zaten guncel, atlandi")
        return 0
    missing = []
    for old, new in EDITS:
        if old not in text:
            missing.append(old[:90])
            continue
        text = text.replace(old, new)
    if missing:
        print("HATA: bulunamadi:")
        for m in missing:
            print("  -", m)
        return 1
    P.write_text(text, encoding="utf-8")
    print("README guncellendi")
    return 0


if __name__ == "__main__":
    sys.exit(main())
