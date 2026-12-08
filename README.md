# RouteX Instagram otomatik paylaşım

Her gün 19:00 bir post (`kuyruk.json`), 13:00 bir hikaye (`hikaye.json`), iki günde bir 13:30 bir Reels (`reels.json`, 8 Aralık 2026'dan başlayarak) paylaşılır. GitHub her 15 dk çalışır, saati gelmiş dilimi paylaşır (`durum.json`). Postta `gorseller` listesi varsa carousel olarak gider.

- Sırayı değiştirmek: `kuyruk.json` içinde postların yerini değiştir.
- Görseli değiştirmek: `gorseller/` altındaki aynı adlı dosyayı yenisiyle değiştir.
- Elle denemek: Actions → "Instagram paylaşımı" → Run workflow (kuru = 1 sadece dener).
