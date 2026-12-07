"""RouteX Instagram otomatik paylaşım.

Her çalıştırmada kuyruk.json içindeki ilk paylaşılmamış postu Instagram'a gönderir
ve sonucu kuyruk.json'a yazar. GitHub Actions günde iki kez çalıştırır.

Gerekli ortam değişkenleri (GitHub Secrets):
  IG_USER_ID  Instagram işletme hesabının kimliği
  IG_TOKEN    Facebook Sayfası erişim anahtarı (instagram_content_publish izinli)
İsteğe bağlı:
  GORSEL_KOK  Görsellerin herkese açık adres kökü (varsayılan: bu reponun raw adresi)
  TUR         "hikaye" ise hikaye.json, "reels" ise reels.json sırasından paylaşır
  KURU        "1" ise hiçbir şey paylaşmaz, sadece ne paylaşılacağını yazar
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://graph.facebook.com/v21.0"
KUYRUK = {"hikaye": "hikaye.json", "reels": "reels.json"}.get(os.environ.get("TUR"), "kuyruk.json")


def istek(yol, veri=None, yontem="GET"):
    url = f"{API}/{yol}"
    if yontem == "GET" and veri:
        url += "?" + urllib.parse.urlencode(veri)
        veri = None
    govde = urllib.parse.urlencode(veri).encode() if veri else None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=govde, method=yontem), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        hata = e.read().decode(errors="replace")
        raise SystemExit(f"Instagram hatası ({e.code}): {hata}")


def main():
    kuyruk = json.load(open(KUYRUK, encoding="utf8"))
    hedef = os.environ.get("HEDEF")  # deneme için belirli bir post
    sira = next((k for k in kuyruk if (k["id"] == hedef if hedef else not k.get("paylasildi"))), None)
    if not sira:
        print("Kuyrukta paylaşılacak post kalmadı.")
        return

    repo = os.environ.get("GITHUB_REPOSITORY", "")
    dal = os.environ.get("GITHUB_REF_NAME", "main")
    kok = os.environ.get("GORSEL_KOK") or f"https://raw.githubusercontent.com/{repo}/{dal}"
    gorsel_url = f"{kok}/{urllib.parse.quote(sira.get('gorsel') or sira.get('video', ''))}"
    print(f"Sıradaki: {sira['sira']}. post ({sira['id']}) → {gorsel_url}")

    if os.environ.get("KURU") == "1":  # 2 = Instagram'da hazırla, yayınlama
        print("KURU mod: paylaşılmadı.\n---\n" + sira.get("aciklama", "(hikaye)") + "\n" + str(sira.get("gorseller", "")))
        return

    ig, token = os.environ.get("IG_USER_ID"), os.environ.get("IG_TOKEN")
    if not ig or not token:
        print("IG_USER_ID / IG_TOKEN henüz ayarlanmadı; paylaşım atlandı.")
        return
    def bekle(kid, tur=30):
        for _ in range(tur):  # Instagram medyayı işleyene kadar bekle (görsel ~5 dk, video ~15 dk)
            durum = istek(kid, {"fields": "status_code", "access_token": token}).get("status_code")
            if durum == "FINISHED":
                return
            if durum in ("ERROR", "EXPIRED"):
                raise SystemExit(f"Görsel işlenemedi: {durum}")
            time.sleep(10)
        raise SystemExit("Görsel zamanında işlenmedi.")

    url = lambda g: f"{kok}/{urllib.parse.quote(g)}"
    if os.environ.get("TUR") == "hikaye":
        kap_id = istek(f"{ig}/media", {"image_url": gorsel_url, "media_type": "STORIES", "access_token": token}, "POST")["id"]
    elif sira.get("video"):  # Reels: video + isteğe bağlı kapak; akışta da görünür
        veri = {"media_type": "REELS", "video_url": url(sira["video"]), "caption": sira["aciklama"], "share_to_feed": "true", "access_token": token}
        if sira.get("kapak"):
            veri["cover_url"] = url(sira["kapak"])
        kap_id = istek(f"{ig}/media", veri, "POST")["id"]
        bekle(kap_id, 90)
        if os.environ.get("KURU") == "2":
            print(f"DENEME: {sira['id']} (Reels) Instagram'da hazırlandı ama yayınlanmadı ({kap_id}).")
            return
    elif sira.get("gorseller"):  # carousel: 2-10 kare
        cocuklar = []
        for g in sira["gorseller"]:
            c = istek(f"{ig}/media", {"image_url": url(g), "is_carousel_item": "true", "access_token": token}, "POST")["id"]
            bekle(c)
            cocuklar.append(c)
        kap_id = istek(f"{ig}/media", {"media_type": "CAROUSEL", "children": ",".join(cocuklar),
                                         "caption": sira["aciklama"], "access_token": token}, "POST")["id"]
    else:
        kap_id = istek(f"{ig}/media", {"image_url": gorsel_url, "caption": sira["aciklama"], "access_token": token}, "POST")["id"]
    if not sira.get("video"):
        bekle(kap_id)
    if os.environ.get("KURU") == "2":
        print(f"DENEME: {sira['id']} Instagram'da hazırlandı ama yayınlanmadı ({kap_id}).")
        return

    yayin = istek(f"{ig}/media_publish", {"creation_id": kap_id, "access_token": token}, "POST")
    sira["paylasildi"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    sira["medya_id"] = yayin.get("id")
    json.dump(kuyruk, open(KUYRUK, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    kalan = sum(1 for k in kuyruk if not k.get("paylasildi"))
    print(f"Paylaşıldı: {sira['id']} (medya {sira['medya_id']}). Kalan: {kalan}")


if __name__ == "__main__":
    sys.exit(main())
