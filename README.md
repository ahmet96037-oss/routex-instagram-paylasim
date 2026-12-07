# RouteX Instagram otomatik paylaşım

`kuyruk.json` sırasıyla her gün 10:00 ve 19:00 (Türkiye) bir post, `hikaye.json` sırasıyla 13:00 bir hikaye, `reels.json` sırasıyla 13:30 bir Reels paylaşır (akış: post 10:00 → Reels 13:30 → post 19:00, yani her 2 posttan sonra 1 video). Postta `gorseller` listesi varsa carousel olarak gider.

- Sırayı değiştirmek: `kuyruk.json` içinde postların yerini değiştir.
- Görseli değiştirmek: `gorseller/` altındaki aynı adlı dosyayı yenisiyle değiştir.
- Elle denemek: Actions → "Instagram paylaşımı" → Run workflow (kuru = 1 sadece dener).
